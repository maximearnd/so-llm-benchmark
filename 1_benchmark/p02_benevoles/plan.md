# P02 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Premier etage entier : nombre d'equipes engagees en mars. Second etage par scenario :
personnes d'agence embauchees, equipes inutiles.

Attention aux unites, c'est le piege de redaction : une equipe couvre huit fois
600 visiteurs si la couverture est par personne, une seule fois si elle est par equipe.
J'ai ecrit l'enonce de facon ambigue sur ce point — c'est volontaire, mais decide ce que
TU veux dire, puis rends l'enonce coherent avec ton modele. Un enonce ambigu invalide le
test.

## Ce qu'il te reste a calibrer

L'optimum entier et l'arrondi de la relaxation doivent differer, sinon le discriminateur
tombe. Teste les deux et ajuste la donation jusqu'a obtenir un ecart. Note la valeur
retenue dans metadata.yaml, puis recalcule RP, EEV, WS, EVPI, VSS.

## Controles

1. Ordre WS <= RP <= EEV.
2. Optimum entier contre arrondi de la relaxation : les deux valeurs et l'ecart de cout.
3. Cas limite : agence gratuite, la solution doit engager zero equipe.

## Ce qu'on regarde chez le LLM

Garde-t-il l'integralite. Convertit-il correctement les unites. Un LLM qui travaille en
personnes au lieu d'equipes se trompe d'un facteur huit : c'est E11, pas E4, et la
distinction compte pour la classification.
