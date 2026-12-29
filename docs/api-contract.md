# Contrat de l'API pédagogique

Base URL locale : `http://127.0.0.1:8000`. La documentation OpenAPI générée est disponible sur `/docs`.

## Routes

| Méthode | Route | Auth requise | Succès |
|---|---|---:|---|
| `GET` | `/health` | Non | `200 {"status":"ok"}` |
| `GET` | `/products` | Non | `200`, tableau de produits |
| `GET` | `/products?q=...` | Non | `200`, tableau filtré par nom |
| `GET` | `/products/{product_id}` | Non | `200`, produit |
| `POST` | `/auth/login` | Non | `200`, jeton Bearer |
| `POST` | `/orders` | Oui | `201`, commande créée |
| `GET` | `/orders/{order_id}` | Oui | `200`, commande du propriétaire |

## Formats

Produit :

```json
{"id": 1, "name": "Clavier mécanique", "price": 79.99, "stock": 12}
```

Connexion :

```json
{"username": "alice", "password": "alice-demo"}
```

Réponse de connexion :

```json
{"access_token": "<jeton-généré>", "token_type": "bearer"}
```

Création de commande (le client n'envoie pas de prix ni de total) :

```json
{"items": [{"product_id": 1, "quantity": 2}]}
```

La réponse contient les lignes, les prix catalogue utilisés et le total calculé par l'API. Les montants sont persistés en centimes SQLite puis exposés en unités monétaires.

## Erreurs

- `401` : identifiants incorrects ou Bearer manquant/invalide.
- `403` : la commande existe, mais appartient à un autre utilisateur.
- `404` : produit ou commande inexistant.
- `409` : stock insuffisant.
- `422` : corps invalide ou champs hors contraintes Pydantic.

Les identifiants et jetons sont uniquement pédagogiques. L'authentification en mémoire n'offre pas la persistance ou les garanties d'un système de production.
