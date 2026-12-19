# Banque de problèmes — vue d'ensemble

Quinze problèmes, répartis selon les minima imposés par le brief (slide 9) avec une marge
sur chaque classe. Trois problèmes d'origine « manuel », le maximum autorisé, gardés
volontairement pour pouvoir rapporter les résultats séparément selon l'origine.

| # | Dossier | Classe | Origine | Discriminateur |
|---|---|---|---|---|
| 01 | soufflerie | biétagé LP | original | substitution à sens unique ; la décision SP réserve moins de subsonique et plus de transonique que la décision EV |
| 02 | benevoles | biétagé MILP | original | premier étage entier ; piège d'unités équipe / personne |
| 03 | drones | biétagé | original | VSS = 0 exactement, contrôle négatif de la valeur de l'information |
| 04 | elevage | biétagé LP | adapté | engagement coopérative : palier de prix au-dessus, rachat plus cher en dessous |
| 05 | collecte_lait | biétagé | original | recours infaisable ; la bonne réponse est un diagnostic, pas une décision |
| 06 | velos | contrainte indiv. | original | quantile empirique à 90 % contre moyenne |
| 07 | blanchisserie | contrainte jointe | original | jointe traitée comme quatre individuelles : 0,9⁴ = 0,656 |
| 08 | navettes | contrainte indiv. | original | loi exacte énumérable contre approximation normale |
| 09 | fonderie | CVaR | original | Rockafellar–Uryasev ; forward au-dessus du spot moyen |
| 10 | maintenance | moyenne-risque | original | semi-écart supérieur, linéarisable ; une variance ne l'est pas |
| 11 | eolienne | CVaR vs espérance | original | 1 rechange en espérance, 2 en CVaR 95 % |
| 12 | surbooking | statique | adapté | fractile inversé : 0,27 et non 0,73 |
| 13 | sols | statique | adapté | optimum exact 5, approximation 1/√p donne 4 |
| 14 | base_isolee | robuste vs SP | original | deux plans demandés explicitement ; pire cas injustifié partout |
| 15 | microcentrale | biétagé | original | EVPI = 0 et VSS = 0, plafond réglementaire saturé partout |

## Couverture

| Classe imposée | Minimum | Prévu |
|---|---|---|
| Biétagé LP/MILP à recours | 3 | 5 (01, 02, 03, 04, 05) |
| Contrainte en probabilité | 2 | 3 (06, 07, 08) |
| Objectif averse au risque | 2 | 3 (09, 10, 11) |
| Choix libre | 3 | 4 (12, 13, 14, 15) |

Le 15 est classé en libre bien qu'il soit biétagé : il peut basculer dans la première
classe si l'un des cinq autres est écarté.

## Avancement au 16/12/2026

**Formulations de référence écrites et compilées : 8 sur 15.**

| Carte | `reference.tex` | Calibrage | Remarque |
|---|---|---|---|
| 01 soufflerie | fait | **code OK** | SP (14, 10) contre EV (15, 8) |
| 02 bénévoles | fait | **code OK** | coût équipe 140 €/personne ; ambiguïté d'unités tranchée |
| 03 drones | fait | **code OK** | VSS = 0 |
| 04 élevage | fait | **corrigé** | EEV refait : le plan EV annonce 425 101 € et en livre 387 974 |
| 05 collecte lait | fait | **code OK** | topologie fixée ; section 6 bis rédigée par l'assistant, à relire |
| 06 vélos | fait | **code OK** | quantile empirique 28 ; piège du quantile inversé |
| 07 blanchisserie | fait | **code OK** | jointe ; l'optimum n'égalise pas les niveaux de service |
| 08 navettes | fait | **corrigé** | F6 porté à 95 ; quatre méthodes, quatre réponses |
| 09 fonderie | fait | **corrigé** | forward porté à 118 €/MWh ; espérance 0 contre CVaR 18 |
| 10 maintenance | fait | **recadré** | λ = 3 fixé ; discriminateur révisé (écart-type) |
| 11 éolienne | fait | **code OK** | k = 1 en espérance, k = 2 en CVaR ; queue à cheval |
| 12 surbooking | fait | **code OK** | fractile 0,27 |
| 13 sols | fait | **code OK** | optimum 5 contre approximation 4 |
| 14 base isolée | fait | **code OK** | largage ramené à 1 200 €/m³ |
| 15 microcentrale | fait | **code OK** | EVPI = VSS = 0 |

**Deux calibrages corrigés en cours de route.** Sur la 14, le plan stochastique sortait
identique au plan garanti, donc un raisonnement en pire cas trouvait la bonne réponse sans
modéliser. Sur la 02, l'optimum coïncidait avec le maximum jamais nécessaire, même
problème. Les deux sont tracés dans leur `metadata.yaml`.

**Reste à produire partout** : `reference.py` et `results.json`. Le brief autorise l'IA
sur le code.

## État de calibrage

Six problèmes ont leur piège vérifié numériquement, chiffres dans leur `plan.md` :
01, 03, 07, 11, 13, 15.

Les quinze cartes ont leur `reference.py` : écrit, exécuté et comparé aux valeurs
calculées à la main le 16/12/2026. RSOME 1.3.1, validé d'abord sur GreenCrate (les cinq
valeurs du brief reproduites au centime). Un seul écart détecté, sur la 04, et il venait du
calcul manuel. Les six dernières ont été faites le 16/12 sans attendre les séances : les notations des
contraintes en probabilité et de la CVaR sont standard, à réaligner si Fang en utilise
d'autres. Quatre calibrages corrigés en tout (02, 04, 08, 09, 14) et un recadrage (10).
Leur `plan.md` dit exactement quoi vérifier et quoi ajuster si le piège ne tient pas.

Trois demandent une décision de ta part avant modélisation : 02 (ambiguïté d'unités à
trancher), 10 (poids de risque fixé ou frontière).

## Dans chaque dossier

`description.md` est l'énoncé prêt à envoyer au LLM, en anglais, sans vocabulaire du
cours. `data.csv` porte les scénarios. `metadata.yaml` est rempli sauf auteur et date.
`plan.md` liste ce qu'il reste à faire, les valeurs attendues et les contrôles — **à
supprimer avant de zipper le paquet**, il ne fait pas partie des livrables.

Manquent partout, et c'est voulu : `reference.tex` et `reference.py`, qui doivent être de
ta main (slide 18 du brief).

## Outillage et protocole, 16/12/2026

Aucun kit de départ n'était disponible sur Edunao, donc tout a été construit. Voir
`CONVENTIONS.md` pour le détail.

- Les quinze `results.json` sont produits par les `reference.py` eux-mêmes, via
  `_tools/so_results.py`. Quarante-cinq contrôles, tous au vert.
- `_tools/score.py` calcule les quatre métriques du brief et journalise en CSV. Testé
  sur trois réponses fictives, dont deux fautives, dans `reponses/_essai/`.
- `_tools/prompts.md` fige trois stratégies de prompting, deux obligatoires et une
  d'auto-critique, avec un format de réponse JSON imposé pour rendre le dépouillement
  mécanique.
- `_tools/grille_notation.md` est la même grille sous forme de feuille à cocher.
- `_tools/faire_paquet.sh` assemble le zip du 31/01 : 114 fichiers, six par carte, sans
  les `plan.md`.

Reste à faire avant le gel du protocole du 20/01/2027 : relire la section 6 bis de la 05
et le choix λ = 3 de la 10, décider si la stratégie C est tenue sur les cinq cartes à
triple répétition, et lancer les premiers essais.
