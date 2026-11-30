# Guide de contribution — Gestion-notes

## 1. Organisation des branches

- `main` : branche stable contenant les versions validées.
- `develop` : branche centrale d'intégration.
- `feature/nom-tache` : développement d'une fonctionnalité ou réalisation d'une tâche.
- `hotfix/nom-correction` : correction urgente d'une version stable.

## 2. Conventions de travail

- Ne jamais travailler directement sur `main` ou `develop`.
- Créer une branche personnelle à partir de `develop`.
- Effectuer des commits réguliers et atomiques.
- Utiliser des noms de branches explicites.
- Ouvrir une Pull Request vers `develop`.
- Faire relire son travail par un autre membre.
- Supprimer les branches temporaires après leur fusion.

## 3. Convention des commits

Utiliser le format Conventional Commits :

`type(scope): description`

Exemples :
- `feat(notes): ajoute le calcul de moyenne`
- `fix(export): corrige le format CSV`
- `docs: met à jour le guide`
- `test(classement): ajoute un test`
- `refactor(notes): simplifie le calcul`
- `chore: met à jour les dépendances`
- `ci: ajoute les tests automatiques`

## 4. Workflow de contribution

1. Se positionner sur `develop`.
2. Récupérer les dernières modifications avec `git pull`.
3. Créer une branche personnelle.
4. Effectuer les modifications.
5. Tester le travail.
6. Créer des commits explicites.
7. Pousser la branche sur GitHub.
8. Ouvrir une Pull Request vers `develop`.
9. Demander une revue.
10. Fusionner après validation.

## 5. Utilisation des hooks Git partagés

Les hooks permettent de contrôler automatiquement les commits.

Après récupération du dépôt, chaque membre doit activer les hooks avec :

```bash
git config core.hooksPath .githooks
```

Vérifier leur activation :

```bash
git config --get core.hooksPath
```

Le résultat attendu est :

`.githooks`

Deux contrôles sont prévus :

- `commit-msg` : vérifie le format Conventional Commits.
- `pre-commit` : bloque les fichiers `.env`, les clés privées et les fichiers dépassant 5 Mo.

Pour tester les hooks, chaque membre doit effectuer un commit valide et vérifier qu'un commit non conforme est refusé.

Si les hooks ne fonctionnent pas, vérifier que le dossier `.githooks` est présent et que les scripts sont exécutables.

## 6. Pull Requests

Chaque Pull Request doit :

- Avoir un titre explicite.
- Décrire les modifications effectuées.
- Associer une Issue lorsque cela est pertinent.
- Présenter les tests réalisés.
- Être relue et approuvée avant fusion.

## 7. Version stable

La branche `main` contient uniquement les versions stables et validées du projet. Les nouvelles versions sont intégrées depuis `develop` après validation.