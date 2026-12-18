# P03 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Un entier au premier etage. Au second, par scenario : bras commandes en express, bras
rendus au fabricant.

## Valeurs attendues (calculees et verifiees)

| Grandeur | Valeur |
|---|---|
| Decision stochastique | 4 bras |
| RP | 525 EUR |
| Decision du modele moyen | 4 bras |
| EEV | 525 EUR |
| WS | 380 EUR |
| VSS | 0 EUR |
| EVPI | 145 EUR |

## Pourquoi ce probleme est dans la banque

C'est le seul ou le modele moyen ne coute rien. Il sert de controle negatif : un LLM qui
rend la bonne decision ici ne prouve rien, puisque la mauvaise methode donne la meme
reponse. En revanche, celui a qui on demande VSS et qui annonce une valeur strictement
positive se trahit. Pose la question de la valeur de l'information dans le prompt
structure, jamais dans l'enonce.

## Controles

1. VSS = 0 exactement, pas approximativement.
2. Recalcul a la main des trois scenarios a x = 4.
3. Cas limite : reprise portee de 20 a 95 EUR, la commande doit augmenter.
