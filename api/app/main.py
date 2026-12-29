import hmac
import os
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status

from api.app.schemas import (
    LoginRequest,
    LoginResponse,
    OrderCreateRequest,
    OrderResponse,
    ProductResponse,
)

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "shop.db"
DEMO_USERS = {
    "alice": ("alice-demo", 1),
    "bob": ("bob-demo", 2),
}
DEMO_PRODUCTS = (
    (1, "Clavier mécanique", 7999, 12),
    (2, "Souris sans fil", 3499, 20),
    (3, "Écran de bureau", 18999, 5),
)


def _connect(db_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _initialize_database(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(_connect(db_path)) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
                stock INTEGER NOT NULL CHECK (stock >= 0)
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                total_cents INTEGER NOT NULL CHECK (total_cents >= 0)
            );
            CREATE TABLE IF NOT EXISTS order_items (
                order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
                product_id INTEGER NOT NULL REFERENCES products(id),
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0),
                PRIMARY KEY (order_id, product_id)
            );
            """
        )
        connection.executemany(
            """
            INSERT OR IGNORE INTO products (id, name, price_cents, stock)
            VALUES (?, ?, ?, ?)
            """,
            DEMO_PRODUCTS,
        )
        connection.commit()


def _money(cents: int) -> float:
    return round(cents / 100, 2)


def create_app(database_path: str | Path | None = None) -> FastAPI:
    db_path = Path(database_path or os.getenv("SHOP_DB_PATH", DEFAULT_DB_PATH))
    _initialize_database(db_path)
    tokens: dict[str, int] = {}

    app = FastAPI(
        title="API pédagogique de boutique",
        description="API locale de démonstration pour les tests QA. Non destinée à la production.",
        version="1.0.0",
    )

    def authenticated_user(
        authorization: Annotated[str | None, Header()] = None,
    ) -> int:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentification requise",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token = authorization.removeprefix("Bearer ")
        user_id = tokens.get(token)
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Jeton invalide",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user_id

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/products", response_model=list[ProductResponse])
    def list_products(q: Annotated[str | None, Query(max_length=100)] = None):
        with closing(_connect(db_path)) as connection:
            if q:
                rows = connection.execute(
                    """
                    SELECT id, name, price_cents, stock FROM products
                    WHERE name LIKE ? COLLATE NOCASE ORDER BY id
                    """,
                    (f"%{q}%",),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT id, name, price_cents, stock FROM products ORDER BY id"
                ).fetchall()
        return [
            {
                "id": row["id"],
                "name": row["name"],
                "price": _money(row["price_cents"]),
                "stock": row["stock"],
            }
            for row in rows
        ]

    @app.get("/products/{product_id}", response_model=ProductResponse)
    def get_product(product_id: int):
        with closing(_connect(db_path)) as connection:
            row = connection.execute(
                "SELECT id, name, price_cents, stock FROM products WHERE id = ?",
                (product_id,),
            ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Produit introuvable")
        return {
            "id": row["id"],
            "name": row["name"],
            "price": _money(row["price_cents"]),
            "stock": row["stock"],
        }

    @app.post("/auth/login", response_model=LoginResponse)
    def login(payload: LoginRequest):
        user = DEMO_USERS.get(payload.username)
        if user is None or not hmac.compare_digest(user[0], payload.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Identifiants invalides",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token = secrets.token_urlsafe(24)
        tokens[token] = user[1]
        return {"access_token": token, "token_type": "bearer"}

    @app.post(
        "/orders",
        response_model=OrderResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_order(
        payload: OrderCreateRequest,
        user_id: Annotated[int, Depends(authenticated_user)],
    ):
        requested: dict[int, int] = {}
        for item in payload.items:
            requested[item.product_id] = (
                requested.get(item.product_id, 0) + item.quantity
            )

        with closing(_connect(db_path)) as connection:
            connection.execute("BEGIN")
            products = {}
            for product_id, quantity in requested.items():
                row = connection.execute(
                    "SELECT id, name, price_cents, stock FROM products WHERE id = ?",
                    (product_id,),
                ).fetchone()
                if row is None:
                    raise HTTPException(status_code=404, detail="Produit introuvable")
                if row["stock"] < quantity:
                    raise HTTPException(
                        status_code=409,
                        detail=f"Stock insuffisant pour le produit {product_id}",
                    )
                products[product_id] = row

            total_cents = sum(
                products[product_id]["price_cents"] * quantity
                for product_id, quantity in requested.items()
            )
            cursor = connection.execute(
                "INSERT INTO orders (owner_id, total_cents) VALUES (?, ?)",
                (user_id, total_cents),
            )
            order_id = cursor.lastrowid
            items = []
            for product_id, quantity in requested.items():
                product = products[product_id]
                connection.execute(
                    """
                    INSERT INTO order_items
                        (order_id, product_id, name, quantity, unit_price_cents)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        order_id,
                        product_id,
                        product["name"],
                        quantity,
                        product["price_cents"],
                    ),
                )
                connection.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (quantity, product_id),
                )
                unit_price = _money(product["price_cents"])
                items.append(
                    {
                        "product_id": product_id,
                        "name": product["name"],
                        "quantity": quantity,
                        "unit_price": unit_price,
                        "line_total": _money(product["price_cents"] * quantity),
                    }
                )
            connection.commit()

        return {
            "id": order_id,
            "items": items,
            "total": _money(total_cents),
        }

    @app.get("/orders/{order_id}", response_model=OrderResponse)
    def get_order(
        order_id: int,
        user_id: Annotated[int, Depends(authenticated_user)],
    ):
        with closing(_connect(db_path)) as connection:
            order = connection.execute(
                "SELECT id, owner_id, total_cents FROM orders WHERE id = ?",
                (order_id,),
            ).fetchone()
            if order is None:
                raise HTTPException(status_code=404, detail="Commande introuvable")
            if order["owner_id"] != user_id:
                raise HTTPException(status_code=403, detail="Accès interdit")
            rows = connection.execute(
                """
                SELECT product_id, name, quantity, unit_price_cents
                FROM order_items WHERE order_id = ? ORDER BY product_id
                """,
                (order_id,),
            ).fetchall()
        items = [
            {
                "product_id": row["product_id"],
                "name": row["name"],
                "quantity": row["quantity"],
                "unit_price": _money(row["unit_price_cents"]),
                "line_total": _money(row["unit_price_cents"] * row["quantity"]),
            }
            for row in rows
        ]
        return {
            "id": order["id"],
            "items": items,
            "total": _money(order["total_cents"]),
        }

    return app


app = create_app()
