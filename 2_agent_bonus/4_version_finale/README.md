# Agent correcteur, version finale

La boucle du bonus (slide 14), prête à tourner sur n'importe quelle carte : le LLM formule,
son code tourne, des contrôles SO automatiques passent, un agent correcteur rédige un retour,
le LLM corrige, jusqu'à ce que l'agent n'ait plus rien à signaler ou au plus `MAX_CORRECTIONS`
tours. Les réponses sortent au format des fiches de `1_benchmark/reponses/` : `score.py` les note
sans adaptation.

```
python campagne.py essai_banque P01 P05 P11 P14 P15 --essais 3      # notre banque (+3)
python campagne.py autre_groupe --banque chemin/vers/leur/benchmark  # banque d'un autre groupe (+4)
python campagne.py inedits X03 X05 X13 --conditions B agent          # problèmes durcis de 2_agent_bonus/3_problemes_durcis
python campagne.py fautes X03 X05 X09 X17 X18 --faute --conditions B agent          # fautes injectées (rappel)
python campagne.py fautes_neutre X03 X05 X09 X17 X18 --faute --neutre --conditions B agent  # témoin neutre
python campagne.py essai_banque --renoter                            # renote, sans appel au résolveur
```

Prérequis : Python 3.10+, les bibliothèques importées par les `reference.py` (numpy, scipy), une clé OpenRouter dans la
variable `OPENROUTER_API_KEY` ou dans le fichier `config.CHEMIN_CLE` (hors du repo).

**Démo Streamlit : [`../5_demo/`](../5_demo/README.md)** (`streamlit run 2_agent_bonus/5_demo/app.py`).

## Les trois conditions, appariées

Chaque essai fait UN premier tour, partagé par les trois conditions : la comparaison porte
sur la même réponse de départ, donc l'écart mesuré vient de la correction seule.

| Condition | Ce qui est envoyé au résolveur |
|---|---|
| `B` | le prompt B du benchmark, identique à l'octet près à `1_benchmark/prompts/PNN_B_structure.txt` |
| `C` | B, puis le second tour d'auto-critique du protocole, dans la même conversation |
| `agent` | B, puis jusqu'à `MAX_CORRECTIONS` retours de l'agent correcteur, dans la même conversation |

Une réponse de correction qui ne redonne pas son code ou son bloc JSON (« rien à changer,
la décision précédente tient », ce que la consigne C autorise) garde ceux du tour d'avant ;
la trace le signale (`code_herite`, `json_herite`).

La condition A se lance avec `1_benchmark/_tools/run_llm.py`, elle ne dépend pas de l'agent.

## Les fichiers

| Fichier | Rôle | Lit une référence ? |
|---|---|---|
| `config.py` | modèles, nombre de tours, délais, budget, chemins | non |
| `llm.py` | appel OpenRouter, journal des coûts réels, plafond de budget | non |
| `reponse.py` | bloc JSON final, code Python, exécution isolée du code | non |
| `controles.py` | contrôles SO déterministes (format, exécution, E10, E8), preuves en anglais comme la consigne | non |
| `fautes.json` | fautes de modélisation connues, injectées par `--faute` (mesure du rappel) | non |
| `instructions/correcteur.md` | consigne de l'agent correcteur, modifiable sans toucher au code | non |
| `boucle.py` | la boucle : énoncé → B, C, agent ; trace de chaque tour | **non** |
| `notation.py` | métriques après coup : `score.py` pour notre banque, `evaluer()` sinon | oui |
| `campagne.py` | lance une campagne, écrit fiches, traces, `notes.csv`, `bilan.md` | via `notation.py` |
| `complements_notation.json` | alias et chiffrages acceptés en plus de ceux de `1_benchmark/_tools` | (référence) |

Étanchéité : `boucle.py` et tout ce qu'il importe ne reçoivent que le texte de
`description.md`. Seul `notation.py` ouvre `reference.py`, `results.json` ou `reference.json`,
après la fin de la boucle.

## Ce que produit une campagne (`resultats/<nom>/`)

```
fiches/<llm>_<PID>_<condition>_<essai>.json   format 1_benchmark/reponses, plus _tours, _cout_usd, _trace
traces/<PID>_<essai>/                         prompt.txt, puis par tour : réponse, code, retour de l'agent
                                              trace.json : contrôles, messages envoyés et coût de chaque tour
notes.csv                                     une ligne par fiche : état, regret, tours, coût, contrôles échoués
bilan.md                                      tableau par condition, verdicts appariés B → C et B → agent
_config/                                      config.py et instructions figés au lancement
```

Le coût réel de chaque appel est dans `resultats/journal_appels.csv` ; la campagne s'arrête
d'elle-même au-delà de `BUDGET_USD`. Une campagne relancée reprend où elle s'était arrêtée
(les essais déjà écrits sont sautés).

Pour noter les fiches avec l'outil officiel du benchmark, sans passer par `notation.py` :

```
python ../../benchmark/_tools/score.py --tout resultats/<nom>/fiches/
```

(cette commande ajoute ses lignes à `1_benchmark/_tools/journal_scores.csv`).

## Le retour de l'agent

L'agent reçoit l'énoncé, la réponse complète et les contrôles (OK ou ÉCHEC, avec leur preuve).
Sa consigne (`instructions/correcteur.md`) : au plus quatre points, seulement des erreurs de
modélisation dont il est sûr, chacune appuyée sur une citation de l'énoncé, jamais de valeur
numérique. S'il ne trouve rien, il répond `RIEN A CORRIGER` et la boucle s'arrête.

## Résultats de la mise au point (`../2_prototype/JOURNAL.md`, `../2_prototype/experiences/`)

Sur 17 problèmes durcis et 34 réponses naturelles de DeepSeek-flash, l'agent n'a dégradé
aucune réponse juste. Sur des fautes de modélisation injectées et maintenues dans la
conversation, son retour a fait corriger 5 réponses sur 5, contre 0 sur 5 pour un retour
neutre (« vérifie ta réponse »).

Pour la note +4, figer cette version avant de recevoir la banque d'un autre groupe :
`git tag agent-v1 && git push origin agent-v1`.
