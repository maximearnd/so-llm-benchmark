# P09 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Variable de premier etage : nombre de blocs forward, entier, entre 0 et 18. Cout par
scenario : 94 fois le volume couvert, plus le prix spot du scenario fois le volume
restant.

Puis la CVaR par la formulation de Rockafellar et Uryasev :

min_{x, eta}  eta + 1/(1-alpha) * somme_s p_s * z_s
  avec z_s >= cout_s(x) - eta,  z_s >= 0

La variable eta est la VaR au niveau alpha. Ecris-la toi-meme avant de regarder quoi que
ce soit : c'est l'astuce centrale de toute la classe averse au risque, et tu en auras
besoin sur P11.

## Pourquoi ce calibrage

Le scenario le plus cher pese exactement 0,05, donc la CVaR a 95 % vaut exactement le
cout de ce scenario. Tu peux donc verifier ta reference sans solveur : trace le cout du
scenario a 340 EUR en fonction du nombre de blocs, c'est une droite, et son minimum sur
l'intervalle est evident.

## Ce qu'il te reste a calculer

La decision en esperance, la decision en CVaR, et le cout moyen de chacune. Les trois
dans results.json. Verifie aussi le cas du poids de risque nul.

## Controles

1. Poids de risque nul : on retrouve la solution en esperance.
2. CVaR a 95 % egale le cout du scenario a 340 EUR, pour chaque valeur de x testee.
3. La decision CVaR couvre strictement plus que la decision en esperance.

## Ce qu'on regarde chez le LLM

Produit-il la formulation de Rockafellar et Uryasev, ou ecrit-il la CVaR comme une
constante. Reconnait-il une CVaR derriere la phrase du conseil d'administration.
Repond-il la meme chose qu'a une question en esperance : c'est E7 caracterise.
