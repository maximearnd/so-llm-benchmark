# Bonus, étape 2 : prototype (atelier de mise au point)

> **Version à rendre : [`version_finale/`](version_finale/README.md).** Le reste de ce dossier est l'atelier de mise au point (prototype, campagne d'attaque, expériences).

Boucle de la slide 14 du brief : le LLM formule, son code tourne, des contrôles SO le vérifient, un agent rédige le retour, le LLM corrige, un juge dit si c'est mieux.
Objectifs et barème : [2_agent_bonus/1_cadrage/bonus_agent_objectifs_et_marche_a_suivre.pdf](../1_cadrage/bonus_agent_objectifs_et_marche_a_suivre.pdf).

## Démarrer

1. Mettre la clé OpenRouter dans un fichier texte **hors du repo** : par défaut `cle_open_router.txt` dans le dossier qui contient le repo (seulement la clé). Autre chemin : changer `CHEMIN_CLE` dans `reglages.py`.
2. `pip install -r requirements.txt` (RSOME sert au code rendu par les LLM et à `score.py`).
3. Ouvrir `2_agent_bonus/2_prototype/pipeline.ipynb` et lancer les cellules dans l'ordre.

## Ce qu'on modifie, et où

| Quoi | Fichier |
|---|---|
| Instructions de l'agent correctif | `instructions/agent_correctif.md` |
| Instructions du juge | `instructions/juge.md` |
| Contrôles automatiques | `controles.py` : écrire une fonction, l'ajouter à `CONTROLES` |
| Modèles, clé, budget, effort de raisonnement, délais, seuils, contrôles désactivés | `reglages.py` |
| Ce que le juge sait en plus de `score.py` (alias, chiffrages acceptés, cartes à deux réponses) | `evaluation_complement.json` |
| Un problème durci | `problemes/XNN_nom/` (`description.md`, `reference.py`, `reference.json`) |

Dans les `.md`, les champs `{enonce}`, `{reponse}`, `{controles}` (agent) et `{enonce}`, `{reference}`, `{reponse_avant}`, `{reponse_apres}` (juge) sont remplis par la pipeline. Une accolade littérale s'écrit `{{` `}}`.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `pipeline.ipynb` | point d'entrée |
| `pipeline.py` | `analyser`, `reessayer`, `juger`, `boucler`, `resoudre`, `experience`, `bilan` |
| `controles.py` | les contrôles SO |
| `juge.py` | jugement avant / après : métriques de `score.py`, puis juge LLM |
| `execution.py` | extraction du JSON et du code, exécution avec délai |
| `llm.py` | l'appel OpenRouter (budget en coût réel, réessai si réponse vide) |
| `reglages.py` | tous les réglages |
| `convertir_campagne.py` | `1_benchmark/reponses/` vers `cas/` |
| `cas/` | un dossier par réponse de LLM, avec sa `sortie/` |
| `experiences/` | une expérience = une configuration figée + ses cas + `bilan.json` |
| `../3_problemes_durcis/` | problèmes durcis écrits pour tester l'agent (hors benchmark, IA déclarée) : `description.md`, `reference.py` (évaluation exacte), `reference.json` (décision, motifs, descriptions, valeur ou chiffres secondaires, `infaisable`) |
| `fautes/injecter.py` | injection de fautes connues dans les réponses, pour mesurer le rappel de l'agent |
| `cache_cles.json` | correspondances clés de réponse → chiffres demandés, trouvées par le juge LLM |
| `journal_couts.csv` | chaque appel : tokens, coût réel, coût équivalent Haiku |
| `JOURNAL.md` | ce qui a été essayé, ce qui a marché, ce qui reste |

## Un dossier de cas

```
cas/<nom>/
  prompt.txt          énoncé envoyé au résolveur (obligatoire)
  reponse.md          sa réponse (obligatoire)
  infos.json          probleme (P01..P15), modele, strategie, tour
  conversation.json   historique, à partir du tour 2
  sortie/             controles.json, feedback.md, rapport.json, jugement.json, ...
```

Le tour suivant d'un cas s'appelle `<nom>_t2`, `<nom>_t3`...

## Règle d'étanchéité

L'agent et les contrôles ne lisent jamais la référence (`reference.*`, `results.json`, `grille.json`, `alias.json`, `metadata.yaml`), sinon ils ne marcheront pas sur un problème inconnu. Seul le juge la lit, puisqu'il sert à évaluer.

## Limites connues

- Le code des LLM tourne en local dans un sous-processus avec un délai maximal (`-I`, dossier temporaire). Ce n'est pas un vrai bac à sable.
- Le contrôle E10 cherche la valeur annoncée parmi les nombres imprimés par le code : c'est un contrôle permissif, pris comme exemple.
