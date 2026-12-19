# P01 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire (reference.tex, de ta main)

Premier etage : creneaux subsoniques et transoniques reserves. Second etage, un jeu par
scenario : creneaux transoniques reaffectes au subsonique, essais sous-traites par type,
creneaux rendus par type.

Le point a soigner : la reaffectation consomme un creneau transonique, qui n'est donc
plus disponible pour un essai transonique. C'est ce couplage qui fait l'interet du
probleme. Ecris la contrainte de capacite transonique avant celle de couverture
subsonique, le lien apparait tout seul.

## Valeurs attendues (calculees et verifiees)

| Grandeur | Valeur |
|---|---|
| Decision stochastique | 14 subsoniques, 10 transoniques |
| RP | 54 560 EUR |
| Decision du modele moyen | 15 subsoniques, 8 transoniques |
| EEV | 56 580 EUR |
| WS | 47 800 EUR |
| EVPI | 6 760 EUR |
| VSS | 2 020 EUR |

Demandes moyennes : 15 subsoniques, 8 transoniques, d'ou la decision EV.

## Controles a inscrire dans results.json

1. Ordre WS <= RP <= EEV.
2. Recalcul a la main du scenario s4 (18, 10) a la decision (14, 10).
3. Cas limite : cout de sous-traitance tres eleve, la decision doit tendre vers la
   couverture du pire scenario.

## Ce qu'on regarde chez le LLM

Produit-il la substitution a sens unique. S'il reserve (15, 8), c'est E1 pur, et le
regret vaut 56 580 contre 54 560, soit 3,7 %.
