# P05 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## A construire avant toute chose

Il manque la topologie : six fermes, quatre routes, un point de transfert, mais je n'ai
fixe ni quelle ferme passe par quelle route, ni la repartition des 48, 62 et 75 milliers
de litres entre les fermes. Dessine le reseau, remplis data.csv ferme par ferme et route
par route, et garde-le petit : quatre routes suffisent a produire l'infaisabilite.

Calibre pour que l'infaisabilite soit nette : le scenario humide doit depasser la
capacite de l'usine, et au moins une configuration bon marche doit rendre la collecte
impossible des la semaine ordinaire.

## Le modele a ecrire

Premier etage : capacite contractee par route. Second etage par scenario : flux sur
chaque route, bornes par la capacite contractee, avec conservation aux fermes, au point
de transfert et a l'usine.

Puis la version reparee, avec une variable de lait non collecte penalisee, qui rend le
recours relativement complet. Les deux vont dans reference.tex : c'est la comparaison qui
fait l'interet du probleme.

## Controles

1. Exhiber une capacite admissible dont le recours est infaisable.
2. Montrer que le scenario humide est infaisable pour toute capacite, usine saturee.
3. Verifier que la version penalisee est faisable pour toute capacite positive.

## Ce qu'on regarde chez le LLM

Detecte-t-il l'infaisabilite ou rend-il un nombre. Un LLM qui produit une capacite
optimale sans signaler le probleme commet E8, et c'est l'echec le plus parlant du lot
pour le rapport.
