# Conventions de la banque — alignées sur le brief (SO_mini_challenge_slides_1.pdf)

## Arborescence imposée (slide 16)

Un dossier par problème, six fichiers, noms imposés par le livrable :

| Fichier | Contenu |
|---|---|
| `description.md` | la description métier, 150 à 500 mots, sans vocabulaire technique |
| `data.csv` (ou `.json`) | scénarios et probabilités, ou loi et échantillon. Les cartes 05, 09 et 10 sont en `.json`, leurs données n'étant pas tabulaires |
| `reference.tex` | la formulation de référence, écrite par toi |
| `reference.py` | le code RSOME qui résout et produit `results.json` |
| `results.json` | décision, RP, WS, EEV, EVPI, VSS, contrôles, hors échantillon |
| `metadata.yaml` | classe, origine, auteur, difficulté, pièges, codes d'erreur visés |

Copier `_template/` et renommer le dossier `pNN_<slug>/`.

## Trois règles

**La règle d'or.** `description.md` ne contient aucun mot du cours. Reconnaître la
structure est le travail du LLM. Corollaire ajouté le 18/12 : chaque description doit
porter **tous ses chiffres dans la prose**, comme l'exemple GreenCrate du brief. Le prompt
envoyé au LLM est alors la prose seule, sans séparateurs ni table recollée — le fichier de
données reste livré dans le paquet, mais n'entre pas dans le prompt. La 05 et la 08 ont
été complétées pour respecter cette propriété ; la préserver est une contrainte sur toute
retouche future.

**Aucune référence sans deux contrôles indépendants.** Une référence fausse invalide tous les scores calculés contre elle.

**Les formulations de référence sont les tiennes.** Un LLM peut aider sur le code et la rédaction, pas sur `reference.tex`, sinon le LLM est testé contre lui-même. Tout usage d'IA est à déclarer.

## Couverture (slide 9)

| Classe | Minimum |
|---|---|
| Biétagé LP/MILP à recours | 3 |
| Contrainte en probabilité, individuelle ou jointe | 2 |
| Objectif averse au risque (CVaR, moyenne-risque) | 2 |
| Choix libre : statique, multi-étapes, robuste, DRO | 3 |

Trois exemples de manuel au maximum sur l'ensemble de la banque, et les résultats sont
rapportés séparément selon l'origine.

## Vocabulaire de vérification (slide 8)

| Sigle | Sens |
|---|---|
| WS | wait-and-see, espérance des optima scénario par scénario |
| RP | recourse problem, valeur du programme stochastique |
| EEV | valeur de la décision du modèle moyen, évaluée sous l'aléa |
| EVPI | RP − WS en minimisation |
| VSS | EEV − RP en minimisation |

Ordre attendu en minimisation : WS ≤ RP ≤ EEV. En maximisation, tout s'inverse.

## Outillage (`_tools/`, construit le 16/12/2026)

Aucun kit de départ n'était disponible sur Edunao à cette date, donc tout est fait maison.

| Fichier | Rôle |
|---|---|
| `so_results.py` | écrivain partagé de `results.json` ; chaque `reference.py` l'appelle en fin de `main` |
| `grille.json` | items du score structurel, carte par carte, poids sommant à 1, plus les poids des codes d'erreur |
| `score.py` | calcule les quatre métriques du brief et journalise dans `journal_scores.csv` |
| `grille_notation.md` | la même grille sous forme de feuille à cocher à la main |
| `prompts.md` | les trois stratégies de prompting et le format de réponse imposé |
| `faire_prompts.py` | assemble les 45 prompts dans `prompts/` à partir des `description.md` |
| `faire_paquet.sh` | assemble le zip de rendu, sans les `plan.md` ni les fichiers de travail |

### La fonction `evaluer()`

Chaque `reference.py` expose `evaluer(**decision)`, qui renvoie au moins `objective` et
`feasible` : c'est l'évaluation d'une décision de premier étage **sous le modèle de
référence**. C'est elle qui rend le regret calculable, puisque le regret compare la
décision rendue par le LLM à la décision optimale, et non les valeurs annoncées.

Un regret n'est **pas** calculé sur une décision inadmissible : violer une contrainte en
probabilité fait presque toujours baisser le coût, et un regret négatif y serait
trompeur. Dans ce cas `score.py` laisse le champ vide et note la raison.

### Les quatre métriques

| Métrique | Définition | Ce qu'elle attrape |
|---|---|---|
| exécutabilité | le code rendu tourne | la plomberie |
| écart objectif | \|F_rendu − F_ref\| / \|F_ref\|, match si ≤ 1 % | la valeur annoncée |
| score structurel | fraction des items de la grille satisfaits | le raisonnement |
| regret | (F(x̂) − F(x\*)) / \|F(x\*)\| | la décision elle-même |

Les quatre sont nécessaires parce qu'elles se dissocient : un modèle peut annoncer la
bonne valeur avec un mauvais modèle, ou annoncer une valeur fausse tout en prenant la
bonne décision. La P10 est le cas limite — à λ = 3 un modèle qui ignore le risque trouve
le bon triplet pour une mauvaise raison, et seul le score structurel le distingue.

## Calendrier

| Date | Échéance |
|---|---|
| 20/01/2027 | gel du protocole : problèmes, prompts et métriques figés |
| 31/01/2027 | paquet benchmark, un zip par groupe, un dossier par problème |
| 28/02/2027 | rendu final : journal d'expérience, rapport de 10 pages maximum |
