# Travailler à plusieurs sur ce repo

On est plusieurs, chacun avec son Claude. Le risque n'est pas le code, c'est que deux personnes (ou deux Claude) modifient le même fichier en même temps, ou qu'une modification casse une référence sans que personne le voie. Ces règles évitent ça.

## Le cycle de base

```bash
git pull                         # TOUJOURS avant de commencer
git switch -c thibault/p08-loi-exacte   # une branche par tâche : prenom/sujet
# ... travail ...
git add <fichiers>
git commit -m "p08: passe la contrainte en loi exacte"
git push -u origin thibault/p08-loi-exacte
# puis ouvrir une Pull Request sur GitHub, un autre membre relit et merge
```

Petites corrections de doc (typo, README) : commit direct sur `main` accepté, après `git pull`.

## Avant de commencer une tâche

1. Ouvrir [TACHES.md](TACHES.md), mettre son nom sur la ligne, commit + push. Ça prend 30 secondes et évite que deux personnes refassent la même carte.
2. Une tâche = un périmètre de fichiers clair (en général un dossier `pNN_*`, ou un script de `_tools/`).

## Règles qui protègent le benchmark

- **Ne pas réorganiser l'intérieur de `1_benchmark/`.** Les scripts reposent sur cette arborescence (chemins relatifs au dossier, quel que soit son nom) et le brief l'impose.
- **`reference.tex` est écrit par un humain.** Claude peut aider sur le code et la rédaction, pas sur la formulation de référence (slide 18 du brief), sinon le LLM est testé contre lui-même. Tout usage d'IA est déclaré dans `metadata.yaml`.
- **Toute modification d'une référence passe par une PR relue**, avec dans la description les anciennes et nouvelles valeurs de `results.json`. Une référence fausse invalide tous les scores calculés contre elle.
- **Modifier une `description.md` impose de régénérer les prompts** (`python 1_benchmark/_tools/faire_prompts.py`) dans le même commit.
- **Après le gel du 20/01/2027**, plus aucune modification de `description.md`, `data.*`, `reference.*`, `_tools/prompts.md`, `_tools/grille.json`. Toute exception est une fiche dans `docs/decisions/`.
- **Jamais de clé API dans un fichier.** `OPENROUTER_API_KEY` vit dans le shell ou dans `.env` (ignoré par git).

## Messages de commit

Préfixe = zone touchée, puis ce qui change, au présent :

```
p06: corrige le quantile empirique à 28
tools: ajoute l'option --modele à run_llm.py
reponses: campagne GPT-5 stratégie C sur P01-P05
docs: compte-rendu réunion du 08/01
rapport: section 3, résultats par classe
```

## Campagnes LLM

Les journaux `_tools/journal_appels.csv` et `_tools/journal_scores.csv` sont en ajout seul et configurés pour fusionner sans conflit (`.gitattributes`). Les fiches de réponses ont des noms uniques `<modele>_<PNN>_<strat>_<essai>.json` : vérifier qu'on n'écrase pas l'essai d'un autre avant de lancer (incrémenter `essai`).

## Décisions et réunions

- Une décision de groupe (choix de λ, retrait d'une carte, ajout d'un modèle testé...) = une fiche `docs/decisions/AAAA-MM-JJ_sujet.md` en suivant le modèle du dossier.
- Une réunion = `docs/reunions/AAAA-MM-JJ.md`.

C'est ce qui nourrira le journal d'expérience du rendu final.
