# X01 Station de ski (problème durci, hors benchmark)

Écrit par Claude (IA) pour tester l'agent, **pas une carte du benchmark** : la règle « référence écrite par un humain » (slide 18) ne s'applique qu'aux cartes livrées. À déclarer comme usage d'IA si ce problème sert dans le rapport.

**Classe** : multi-étapes (3 étapes) sur un arbre à 4 feuilles. Novembre : canons. Fin décembre, après la neige : moniteurs. Mi-janvier, après l'affluence : intérimaires.

**Référence** (`python reference.py`, énumération et MILP concordent) : 3 canons ; 13 moniteurs si décembre est bien enneigé, 4 sinon ; marge espérée 359 790 EUR.

**Pièges visés**
- E3 / E4 : un seul nombre de moniteurs, décidé comme si on ne connaissait pas encore la neige de décembre. Meilleure politique de ce type : 4 canons, 5 moniteurs, regret 3,0 %.
- E5 : probabilités d'affluence prises sans tenir compte de décembre (50 % partout). Regret de l'ordre de 3 %.
- Le second « How many » attend une règle (deux nombres), pas un nombre : le contrôle `questions_toutes_repondues` ne le voit pas, c'est le travail de l'agent.
