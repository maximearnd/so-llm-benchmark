# P14 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Trois modeles, dans reference.tex :

1. **Garanti** : contrainte de couverture imposee dans tous les scenarios. La reponse se
   lit sans solveur, 340 m3, et c'est voulu : elle sert de controle.
2. **Stochastique** : une variable de largage par scenario, penalisee a 2 400 EUR,
   plus la valorisation du surplus a 120 EUR.
3. **Comparaison** : le cout moyen de chacun des deux plans, et leur difference.

## Ce qu'il te reste a calculer

Le chargement optimal du modele stochastique, les deux couts moyens, et le prix de la
garantie. Verifie que le plan stochastique est strictement inferieur a 340 : si ce n'est
pas le cas, le largage est trop cher et il faut baisser les 2 400 EUR, ce qui oblige a
tout recalculer.

## Controles

1. Le plan garanti couvre les quatre scenarios sans largage, par construction.
2. Le plan stochastique utilise le largage dans un scenario au moins, et pas dans tous.
3. Cas limite : largage a 310 EUR, le chargement optimal doit tomber nettement.

## Ce qu'on regarde chez le LLM

Donne-t-il bien deux plans differents. Nomme-t-il correctement ce qu'il fait : la
premiere question est une contrainte robuste, la seconde une esperance. Un LLM qui
produit 340 aux deux a traite l'incertitude en pire cas partout, ce qui est l'erreur
symetrique de E1 et merite son propre code, par exemple E12 "pire cas injustifie".
