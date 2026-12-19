# P11 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Une variable entiere k entre 0 et 8. Cout du scenario : 18 000 k + 450 000 fois le
nombre de pannes non couvertes.

Deux objectifs, deux modeles : l'esperance, puis la CVaR a 95 % par Rockafellar et
Uryasev, la meme formulation que sur P09.

## Valeurs attendues (calculees et verifiees)

| k | E[cout] | CVaR 95 % |
|---|---|---|
| 0 | 81 000 | 720 000 |
| 1 | 31 500 | 288 000 |
| 2 | 36 000 | 36 000 |

Optimum en esperance : k = 1. Optimum en CVaR : k = 2.

Attention a la lecture de la CVaR : la queue a 5 % est a cheval sur deux scenarios,
les 3 % a deux pannes et une partie des 12 % a une panne. Ne te contente pas de prendre
le pire scenario, fais la moyenne ponderee sur la queue. C'est exactement l'erreur
qu'on veut observer chez le LLM, autant ne pas la commettre soi-meme.

## Pourquoi ce probleme est le meilleur du lot

C'est le seul ou une seule phrase de l'enonce fait basculer la reponse, et ou la bonne
reponse se verifie sur une feuille de papier. Mets-le dans le rapport comme exemple
developpe.

## Controles

1. Les trois valeurs du tableau, recalculees a la main.
2. Poids de risque nul : on retrouve k = 1.
3. Cas limite : niveau de confiance a 97 %, la queue ne contient plus que le scenario
   a deux pannes, verifier que la reponse reste k = 2.
