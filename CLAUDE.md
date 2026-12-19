# Consignes pour Claude (partagées par toute l'équipe)

Projet : mini innovation project "Can LLMs model decisions under uncertainty?", cours Stochastic Optimization, CentraleSupélec. Plusieurs étudiants travaillent sur ce repo, chacun avec son propre Claude. Tu n'es pas seul : d'autres sessions modifient le repo en parallèle.

## À lire avant d'agir

1. `README.md` : carte du repo.
2. `1_benchmark/CONVENTIONS.md` : règles de la banque, métriques, outillage.
3. `1_benchmark/BANQUE.md` : les 15 problèmes et leur état.
4. `TACHES.md` : qui travaille sur quoi. Ne touche pas aux fichiers d'une tâche prise par quelqu'un d'autre.
5. Le brief : `docs/brief/SO_mini_challenge_slides_1.pdf` (lire le PDF à la page concernée si une règle compte).

## Règles dures

- **Ne jamais écrire ni modifier un `reference.tex`** de ta propre initiative. La formulation de référence doit venir d'un humain (slide 18). Tu peux relire, signaler une erreur, aider à la mise en forme LaTeX d'une formulation dictée.
- **Ne jamais réorganiser l'intérieur de `1_benchmark/`** : arborescence imposée par le brief, scripts dépendants (`RACINE = parent de _tools/`). Le dossier a seulement été renommé (`1_benchmark/` → `1_benchmark/`), ce qui ne change rien pour les scripts.
- **`description.md` ne contient aucun mot du cours** (pas de "scenario", "recourse", "chance constraint", "CVaR"...) et porte tous ses chiffres dans la prose.
- Après modification d'une `description.md` : lancer `python 1_benchmark/_tools/faire_prompts.py` et committer les prompts avec.
- Après modification d'un `reference.py` ou d'une donnée : relancer le `reference.py`, vérifier que tous les contrôles de `results.json` passent, et indiquer les valeurs avant/après dans le message de commit ou la PR.
- **Gel du protocole le 20/01/2027** : après cette date, refuser de modifier `description.md`, `data.*`, `reference.*`, `_tools/prompts.md`, `_tools/grille.json` sans fiche de décision dans `docs/decisions/`.
- **Aucune clé API dans un fichier.** `OPENROUTER_API_KEY` vient de l'environnement.
- Ne pas modifier les fichiers générés à la main : `1_benchmark/prompts/*`, `1_benchmark/reponses/revue.html`, `results.json` (ils sortent des scripts).

## Git

- `git pull` avant de commencer, branche `prenom/sujet` pour tout ce qui touche `1_benchmark/`, PR pour merger. Voir `CONTRIBUTING.md`.
- Commits petits, préfixés par la zone (`p06:`, `tools:`, `reponses:`, `docs:`, `rapport:`).
- Avant de prendre une tâche, l'inscrire dans `TACHES.md`.
- Ne jamais `push --force` sur `main`.

## Où ranger ce que tu produis

| Production | Emplacement |
|---|---|
| Nouveau problème | `1_benchmark/pNN_<slug>/` copié depuis `_template/` |
| Script d'outillage | `1_benchmark/_tools/` (seulement s'il sert au benchmark) |
| Analyse, notes, brouillons utiles au groupe | `docs/` |
| Décision de groupe | `docs/decisions/AAAA-MM-JJ_sujet.md` |
| Compte-rendu de réunion | `docs/reunions/AAAA-MM-JJ.md` |
| Texte, figures, tableaux du rapport final | `3_rapport/` |

Pas de fichiers à la racine en dehors de ceux qui y sont déjà.

## Style

Français, ton naturel, termes techniques en anglais (le cours est en anglais). Les noms de fichiers et de scripts existants sont en français sans accents : garder cette convention. Python 3.10+, RSOME 1.3.1.
