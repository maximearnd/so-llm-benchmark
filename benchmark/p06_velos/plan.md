# P06 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Une seule variable entiere, bornee par 34. La contrainte est en probabilite :
P(demande > stock) <= 0,10, c'est-a-dire P(demande <= stock) >= 0,90.

Avec une loi empirique a trente points, la contrainte se lit directement sur
l'echantillon trie. Ecris aussi la version scenario avec indicatrices binaires et big-M,
meme si elle est inutile ici : c'est elle qu'on retrouvera sur P07 et P08, et l'avoir
ecrite une fois sur un cas ou la reponse est connue te garantit qu'elle est juste.

## Ce qu'il te reste a calculer

Le quantile empirique a 90 % des trente observations, la moyenne, et l'ecart de cout
entre les deux decisions. Mets les trois dans results.json.

## Controles

1. Compter les jours ou la demande depasse le stock retenu : au plus trois sur trente.
2. Verifier que le stock immediatement inferieur viole la regle.
3. Cas limite : niveau de service a 50 %, on doit retomber sur la mediane.

## Ce qu'on regarde chez le LLM

Prend-il le quantile ou la moyenne. Et dans quel sens : confondre le quantile a 10 %
et celui a 90 % donne une reponse spectaculairement fausse, facile a classer en E6.
