# Stratégie de test

## Objectif

Présenter une démarche QA reproductible combinant l'automatisation UI d'une application de démonstration et la validation contractuelle d'une API locale conçue pour l'exercice.

## Cibles et périmètre

1. **SauceDemo (UI)** : connexion, catalogue et ajout d'un article au panier via Playwright.
2. **API FastAPI (API)** : produits, connexion de démonstration, commandes, calcul du total et contrôle de propriété.

Ces cibles sont indépendantes : l'API locale n'est pas le backend de SauceDemo. La version actuelle ne contient pas de test end-to-end reliant les deux.

## Priorités de risque

| Risque | Impact | Priorité | Couverture |
|---|---:|---:|---|
| Total de commande erroné ou manipulable par le client | Élevé | Haute | Tests API du calcul à partir du catalogue |
| Accès à la commande d'un autre compte | Élevé | Haute | Tests API avec deux utilisateurs |
| Article ajouté absent du panier UI | Élevé | Haute | Test UI du panier |
| Requête invalide acceptée | Moyen | Haute | Tests de validation API |
| Test dépendant d'un état précédent | Moyen | Haute | Base temporaire neuve par test API |
| Échec UI difficile à diagnostiquer | Moyen | Moyenne | Traces et captures sur échec |

## Environnements

- API : SQLite temporaire isolée par test ; base locale uniquement pour l'exécution manuelle.
- UI : Chromium et SauceDemo, dépendants de l'accès réseau.
- CI : suites API et UI exécutées dans des jobs séparés.

## Critères d'entrée

- Dépendances installées depuis `requirements.txt`.
- Chromium installé pour les tests UI.
- API et schéma décrits dans `docs/api-contract.md`.

## Critères de sortie

- Tests API reproductibles, indépendants et passants.
- Tests UI vérifiant les résultats observables, sans attente fixe arbitraire.
- Échecs CI associés à des logs et artefacts utiles.
- Limites et séparation des cibles clairement documentées.

## Hors périmètre

Paiement réel, tests de charge, couverture exhaustive cross-browser, audit d'accessibilité complet et intégration entre l'interface et l'API pédagogique.
