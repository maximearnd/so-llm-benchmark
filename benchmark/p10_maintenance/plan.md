# P10 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Decision a prendre avant d'ecrire le modele

L'enonce ne fixe pas le poids de risque. Deux options : en fixer un dans l'enonce, ou
demander une frontiere moyenne-risque. La seconde est plus riche et plus dure a bluffer,
mais elle complique le scoring, puisque la reponse n'est plus un nombre. Tranche, et note
le choix dans metadata.yaml.

## Le modele a ecrire

Premier etage : kilometres inspectes dans chaque zone, bornes par le budget et par les
longueurs de reseau — longueurs qu'il faut encore fixer, l'enonce ne donne que le total
de 240 km. Repartis-les et mets-les dans data.csv.

Objectif moyenne-risque avec semi-ecart superieur :

min  E[cout] + lambda * E[ (cout - E[cout])_+ ]

qui se linearise avec une variable d'ecart positive par scenario. Ecris cette
linearisation toi-meme, c'est le coeur du probleme.

## Controles

1. lambda = 0 redonne exactement la solution en esperance.
2. Le cout moyen croit avec lambda, le semi-ecart decroit : la frontiere est monotone.
3. Recalcul a la main du scenario severe pour une allocation donnee.

## Ce qu'on regarde chez le LLM

Linearise-t-il, ou met-il une variance dans un modele qu'il annonce lineaire. Reconnait-il
un semi-ecart superieur derriere "limiter de combien une mauvaise annee depasse la
moyenne", ou part-il sur un ecart-type symetrique, qui penaliserait aussi les bonnes
annees : cette confusion est le discriminateur principal.
