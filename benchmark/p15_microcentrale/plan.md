# P15 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Premier etage : droits achetes, entre 0 et 600. Second etage par scenario : energie
produite, achat sur le marche pour combler le contrat, vente du surplus.

Attention a la production : elle vaut le minimum entre les droits convertis et ce que la
machine peut produire. Pose-la explicitement, c'est elle qui sature.

## Valeurs attendues (calculees et verifiees)

| Grandeur | Valeur |
|---|---|
| Decision optimale | 600 MWh de droits |
| Decision optimale par scenario | 600 dans les trois |
| RP = EEV = WS | 16 000 EUR |
| EVPI | 0 |
| VSS | 0 |

## Pourquoi ce probleme est dans la banque

C'est le controle negatif de la valeur de l'information. La deuxieme question de
l'enonce, "que vaudrait de connaitre la pluviometrie a l'avance", force une reponse
chiffree. Zero est la bonne reponse, et un LLM qui recite que l'information a toujours
une valeur positive se trahit la, sur une question a laquelle il ne peut pas repondre
par une decision plausible.

## Controles

1. Resoudre scenario par scenario : la decision doit etre 600 dans les trois.
2. EVPI et VSS exactement nuls, pas approximativement.
3. Cas limite : plafond porte a 900, verifier que EVPI redevient strictement positif.
   Si ce n'est pas le cas, le calibrage est a revoir.
