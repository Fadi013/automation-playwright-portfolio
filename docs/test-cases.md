# Scénarios de test

## API

| ID | Priorité | Scénario | Résultat attendu |
|---|---|---|---|
| API-PROD-01 | Haute | Lister le catalogue | `200`, trois produits déterministes |
| API-PROD-02 | Moyenne | Filtrer par nom sans tenir compte de la casse | `200`, seuls les résultats correspondants |
| API-PROD-03 | Moyenne | Lire un identifiant inconnu | `404`, message fonctionnel |
| API-AUTH-01 | Haute | Connexion d'Alice avec le mot de passe de démonstration | `200`, jeton Bearer |
| API-AUTH-02 | Haute | Connexion avec un mauvais mot de passe | `401` |
| API-ORDER-01 | Haute | Créer une commande sans jeton | `401` |
| API-ORDER-02 | Haute | Créer une commande avec quantités valides | `201`, lignes et total calculés par le serveur |
| API-ORDER-03 | Haute | Créer une commande avec quantité zéro | `422`, aucune commande créée |
| API-ORDER-04 | Haute | Commander un produit absent | `404`, stock inchangé |
| API-ORDER-05 | Haute | Lire la commande d'un autre utilisateur | `403` |
| API-ORDER-06 | Haute | Lire sa propre commande | `200`, détails et total exacts |

## UI

| ID | Priorité | Scénario | Résultat attendu |
|---|---|---|---|
| UI-AUTH-01 | Haute | Connexion du compte de démonstration valide | Catalogue visible avec six articles |
| UI-AUTH-02 | Haute | Connexion avec identifiants invalides | Message d'erreur visible |
| UI-CART-01 | Haute | Ajouter le sac à dos au panier | Article visible, quantité égale à 1 |

## Exécution et limites

Les tests API utilisent une base temporaire indépendante par test. Les tests UI dépendent du site externe SauceDemo et du réseau. Les scénarios UI et API ne constituent pas un parcours intégré.
