# P13 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Pas de solveur ici, une esperance a minimiser sur un entier. Derive l'esperance toi-meme
plutot que de la recopier :

- un lot de k echantillons est negatif avec probabilite (1-p)^k, et coute alors
  1 analyse ;
- sinon il coute 1 + k analyses ;
- donc E[analyses par lot] = 1 + k(1 - (1-p)^k) ;
- avec N/k lots, E[M(k)] = N/k + N(1 - (1-p)^k).

## Valeurs attendues (calculees et verifiees)

| k | E[M(k)] |
|---|---|
| 4 | 435,5 |
| 5 | 426,2 |

Optimum exact : k = 5. Approximation 1/racine(p) : 4,47, donc k = 4 apres arrondi.
Ecart 2,2 %, soit environ 430 EUR sur la facture. Les deux chiffres vont dans
results.json : c'est la comparaison qui est le resultat.

## Controles

1. Balayage complet de k de 2 a 30, courbe en U, minimum unique.
2. Cas limite : p = 0,5, le groupage ne doit plus rien rapporter.
3. Verifier que E[M(1)] vaut exactement N.

## Ce qu'on regarde chez le LLM

Derive-t-il l'esperance ou recite-t-il 1/racine(p). Les deux reponses sont proches, donc
le regret est faible : c'est un bon cas pour montrer dans le rapport qu'un faible regret
ne vaut pas un modele correct, l'argument meme du brief sur GreenCrate.
