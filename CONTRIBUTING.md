# Contribuer à SecureDelete

Merci de votre intérêt pour contribuer à SecureDelete ! Ce document décrit la manière la plus efficace de proposer des correctifs, des améliorations et des rapports de bogues.

## Code of Conduct
Veuillez respecter le [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) du projet. Tout comportement inapproprié peut entraîner le rejet d'une contribution.

## Signaler un problème (issue)
- Ouvrez une issue en expliquant clairement le contexte, les étapes pour reproduire, le système d'exploitation et la version de Python.
- Fournissez des logs ou extraits d'erreur pertinents.

## Proposer un correctif (pull request)
1. Forkez le dépôt et créez une branche nommée `feature/description` ou `fix/description`.
2. Implémentez les changements sur la branche.
3. Ajoutez des tests unitaires pour toute logique critique ou comportement modifié.
4. Exécutez les linters et tests localement (instructions ci‑dessous).
5. Ouvrez une Pull Request vers `main` en décrivant le but du changement et les tests effectués.

## Exigences de qualité
- Respectez le style de code Python (PEP8). Nous recommandons `black` pour le formatage et `ruff`/`flake8` pour le lint.
- Utilisez des messages de commit clairs et concis (ex. `fix(cli): handle large files` ou `feat(cli): add --dry-run`).

## Tests et vérification locale
Idéalement, chaque contribution doit être accompagnée de tests. Pour exécuter les tests et les vérifications locales :

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -U pip
# installer les dépendances de dev si présentes
pip install -r requirements-dev.txt
pytest -q
# lint
black --check .
ruff check .
```

Si `requirements-dev.txt` n'existe pas encore, installez `pytest`, `black` et `ruff` manuellement.

## Processus de revue
- Les PRs seront examinées automatiquement (CI) puis manuellement par un mainteneur.
- Attendez que les checks CI passent avant de demander une revue.

## Sécurité
- Si vous découvrez une vulnérabilité de sécurité, ne publiez pas de détails dans une issue publique : contactez le mainteneur via un canal privé ou ajoutez `security` dans le titre pour attirer l'attention.

## Aide et contacts
- Ouvrez une issue pour toute demande d'aide ou clarification.

Merci pour votre contribution !
