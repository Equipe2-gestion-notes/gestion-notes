# Guide de contribution — Gestion-notes

## 1. Organisation des branches

- `main` : branche stable contenant les versions validées.
- `develop` : branche centrale d'intégration.
- `feature/<numéro>-<sujet>` : développement d'une fonctionnalité ou d'une tâche liée à une issue (par exemple `feature/15-export-json`).
- `fix/<numéro>-<sujet>` : correction d'un bug avant publication (par exemple `fix/9-liste-vide`).
- `release/X.Y.Z` : préparation d'une version, créée depuis `develop`.
- `hotfix/X.Y.Z` : correction urgente d'une version stable, créée depuis `main`.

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

Les hooks versionnés dans `.githooks/` :

- `commit-msg` refuse un message qui ne respecte pas Conventional Commits ;
- `pre-commit` refuse un fichier `.env` (sauf `.env.example`), un fichier de clé privée reconnu à son nom (`.pem`, `.key`, `id_rsa`…) et tout fichier de plus de 5 Mo.

Essai à faire une fois les hooks activés, sur une branche jetable :

```bash
git switch -c essai-hooks
git commit --allow-empty -m "chore: essai du hook"
git commit --allow-empty -m "correction"
git switch develop
git branch -D essai-hooks
```

Le premier commit est accepté, le second est refusé par `commit-msg`.

Sous Windows, le fichier `.gitattributes` impose les fins de ligne Unix (LF) aux scripts de hooks. Un hook local peut être contourné avec `--no-verify` : la CI refait donc le contrôle des messages de commit.

Si les hooks ne s'exécutent pas, vérifier que `core.hooksPath` vaut `.githooks` et que les scripts sont exécutables (`git ls-files --stage .githooks` doit afficher `100755`).
Sous Windows, `chmod` n'existe pas : pour rendre les hooks exécutables dans le dépôt, utiliser `git update-index --chmod=+x .githooks/commit-msg .githooks/pre-commit`, puis commiter.

## 6. Pull Requests

Chaque Pull Request doit :

- Avoir un titre explicite, au format Conventional Commits.
- Viser `develop` (jamais `main`, sauf release et hotfix).
- Décrire le besoin, les modifications effectuées et les tests réalisés.
- Associer l'issue concernée (`Closes #n`, ou `Refs #n` si l'issue est partagée).
- Signaler l'usage d'un outil d'IA dans la description ; chaque ligne doit pouvoir être expliquée.
- Avoir une branche nettoyée avant la revue (`git rebase -i develop`, uniquement sur sa propre branche).

Revue :

- Le relecteur est un autre membre que l'auteur : personne n'approuve sa propre PR.
- La revue est réelle : le relecteur lit les changements et laisse au moins un commentaire utile (question ou remarque) avant d'approuver.
- La CI doit être verte avant la fusion.
- Aucun `git push --force` sur une branche partagée, aucun commit direct sur `main` ou `develop`.
- La fusion se fait avec « Create a merge commit », pour garder les branches visibles dans l'historique.

## 7. Version stable

La branche `main` contient uniquement les versions stables et validées du projet. Les nouvelles versions sont intégrées depuis `develop` après validation.

### Publier une version

1. Créer `release/X.Y.Z` depuis `develop`.
2. Mettre à jour la version dans `pyproject.toml` et `gestion_notes/__init__.py`.
3. Ouvrir une PR de `release/X.Y.Z` vers `main`, la faire relire, la fusionner.
4. Reporter le correctif dans `develop` par une PR de `hotfix/X.Y.Z` vers `develop`.
5. Reporter `release/X.Y.Z` dans `develop`.

### Corriger un bug en production

1. Ouvrir une issue qui décrit le constat et les conditions de reproduction.
2. Créer `hotfix/X.Y.Z` depuis `main`, corriger, tester et mettre à jour la version.
3. Ouvrir une PR vers `main`, puis créer un tag annoté (par exemple `v1.0.1`).
4. Reporter le correctif