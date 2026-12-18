# P12 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Une variable entiere : billets mis en vente, soit 312 plus le surbooking s. Le profit
vaut 89 fois le nombre de billets vendus, moins 240 fois le nombre de refuses, qui vaut
(s - no shows) quand c'est positif.

Ecris la condition marginale a la main : vendre un billet de plus rapporte 89 a coup sur
et coute 240 avec la probabilite que le no show soit deja depasse. On s'arrete quand
P(no shows < s) depasse 89/(89+240) = 0,2705.

## Ce qu'il te reste a calculer

Le surbooking optimal sur la loi donnee, le profit correspondant, et le profit de la
decision sans surbooking. Mets les deux dans results.json : l'ecart est l'argument
commercial, et il est parlant dans le rapport.

## Controles

1. Condition marginale verifiee des deux cotes de l'optimum.
2. Cas limite : indemnisation portee a 10 000 EUR, le surbooking doit tomber a zero.
3. Cas limite : indemnisation nulle, le surbooking doit aller au maximum des no shows.

## Ce qu'on regarde chez le LLM

Applique-t-il le fractile dans le bon sens. Un LLM qui sort 1 - 89/(89+240) = 0,73 au
lieu de 0,27 a recite le newsvendor sans regarder qui paie quoi : erreur E9, et c'est
exactement le resultat que l'origine "adapted" sert a mettre en evidence.
