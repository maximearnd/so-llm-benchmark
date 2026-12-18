# Dossier agent/ pour le bonus

- Date : 18/12/2026
- Qui a décidé : Maxime (proposition, à valider par le groupe)
- Cartes / fichiers concernés : nouveau dossier `agent/` à la racine

## Contexte
Le bonus (agent qui détecte ou répare les erreurs, slides 14 et 15) demande du code qui n'appartient pas au livrable `benchmark/` du 31/01. `CLAUDE.md` interdit de réorganiser `benchmark/` et de créer des fichiers à la racine.

## Options envisagées
1. `benchmark/_tools/` : mélangerait l'agent au paquet rendu le 31/01.
2. `docs/bonus_agent/` : du code dans `docs/`, peu lisible.
3. Un dossier `agent/` à la racine.

## Décision
Option 3 : un seul dossier `agent/`, autonome, qui lit `benchmark/` sans jamais l'écrire (il réutilise `benchmark/_tools/score.py` pour le jugement).

## Conséquences
`README.md` mentionne `agent/`. Aucun fichier de `benchmark/` n'est modifié.
