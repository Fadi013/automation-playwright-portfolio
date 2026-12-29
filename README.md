# Portfolio QA — Python, Playwright et API FastAPI

Projet pédagogique de portfolio pour illustrer une démarche QA : analyse des risques, tests UI avec Playwright, tests d'une API dédiée, isolation des données, diagnostic et intégration continue.

## Deux cibles de test distinctes

- **UI :** [SauceDemo](https://www.saucedemo.com/), application de démonstration testée avec Python, pytest et Playwright.
- **API :** API locale de boutique développée avec FastAPI et SQLite, utilisée pour tester les contrats HTTP, validations et règles métier.

Ces deux applications ne sont **pas connectées**. Les tests UI ne testent pas l'API FastAPI, et les tests API ne testent pas SauceDemo. Il n'y a pas de parcours intégré de bout en bout entre elles.

## Couverture actuelle

| Suite | Scénarios |
|---|---|
| API | Liste et filtre des produits, produit absent, connexion valide/invalide, authentification, création de commande, calcul du total côté serveur, validation des données, accès à la commande d'un autre utilisateur |
| UI | Connexion, refus de connexion, catalogue, ajout au panier et vérification de son contenu |

La suite UI utilise le compte de démonstration public SauceDemo `standard_user` / `secret_sauce`. N'utilise jamais de compte personnel ni de secret réel dans les tests.

## Prérequis

- Python 3.10 ou plus récent
- Git
- Connexion Internet pour télécharger les dépendances et accéder à SauceDemo

## Installation

### Windows (PowerShell)

Depuis la racine du dépôt :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install chromium
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install chromium
```

## Démarrer l'API locale

Depuis la racine du dépôt :

```bash
python -m uvicorn api.app.main:app --reload
```

- API : <http://127.0.0.1:8000>
- Documentation interactive : <http://127.0.0.1:8000/docs>
- OpenAPI : <http://127.0.0.1:8000/openapi.json>

L'API utilise `api/shop.db` en mode local et crée les produits de démonstration au premier démarrage. La base générée est ignorée par Git. Les tests utilisent une base SQLite temporaire séparée et ne modifient pas cette base locale.

### Comptes fictifs de l'API

| Utilisateur | Mot de passe |
|---|---|
| `alice` | `alice-demo` |
| `bob` | `bob-demo` |

Ils sont uniquement destinés à cet exercice. L'authentification simplifiée de cette API **n'est pas destinée à la production**.

### Contrat API

| Méthode et route | Résultat |
|---|---|
| `GET /products?q=clavier` | Liste des produits, filtrage optionnel insensible à la casse |
| `GET /products/{product_id}` | Détail d'un produit |
| `POST /auth/login` | Jeton de démonstration pour les identifiants valides |
| `POST /orders` | Création d'une commande authentifiée ; les prix sont calculés par l'API |
| `GET /orders/{order_id}` | Lecture par le propriétaire de la commande |

Codes d'erreur principaux : `401` authentification absente/invalide, `403` ressource appartenant à un autre compte, `404` ressource absente et `422` données invalides. Voir [`docs/api-contract.md`](docs/api-contract.md) pour les détails.

## Exécuter les tests

```bash
# Suite API, sans navigateur
pytest -m api

# Suite UI Playwright
pytest -m ui

# Toute la suite
pytest
```

Exécuter un fichier ou un test précis :

```bash
pytest api/tests/test_orders.py
pytest ui/tests/test_shop.py::test_user_can_add_product_to_cart
```

La configuration Playwright conserve une trace et une capture d'écran uniquement lors d'un échec. Les artefacts sont placés dans `test-results/`. Pour ouvrir une trace :

```bash
python -m playwright show-trace test-results/<dossier-du-test>/trace.zip
```

L'URL UI peut être remplacée avec la variable `BASE_URL` :

```powershell
$env:BASE_URL = "https://www.saucedemo.com"
pytest -m ui
```

```bash
BASE_URL=https://www.saucedemo.com pytest -m ui
```

Les identifiants SauceDemo sont configurables avec `UI_USERNAME` et `UI_PASSWORD`. Les valeurs par défaut correspondent au compte public de démonstration.

## Structure

```text
.
├── .github/workflows/tests.yml
├── api/
│   ├── app/
│   │   ├── main.py
│   │   └── schemas.py
│   └── tests/
│       ├── conftest.py
│       ├── test_auth_products.py
│       └── test_orders.py
├── docs/
│   ├── api-contract.md
│   ├── defect-examples.md
│   ├── test-cases.md
│   └── test-strategy.md
├── ui/tests/test_shop.py
├── conftest.py
├── pytest.ini
└── requirements.txt
```

## CI

GitHub Actions exécute les tests API et UI dans deux jobs séparés. Le job UI installe Chromium et conserve `test-results/` en artefact en cas d'échec. La suite UI dépend de l'accessibilité de SauceDemo et d'Internet ; la suite API est locale et déterministe.

## Démarche QA et limites

Les scénarios et les risques sont détaillés dans [`docs/test-strategy.md`](docs/test-strategy.md) et [`docs/test-cases.md`](docs/test-cases.md). Les vérifications responsive et accessibilité exhaustive, les tests de charge, les paiements réels et une intégration UI/API ne font pas partie de cette première version.

## Licence

Projet d'apprentissage et de portfolio.
