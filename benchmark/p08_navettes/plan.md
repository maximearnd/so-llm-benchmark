# P08 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Une variable entiere : nombre de navettes. Contrainte : P(demande du pic <= 88 fois le
nombre de navettes) >= 0,95.

La loi de la demande est la somme de onze termes, chacun valant la charge du vol avec
probabilite 0,7 et zero sinon. Enumere les 2048 combinaisons et leurs probabilites : tu
obtiens la loi exacte, donc le quantile exact, sans simulation. C'est le point fort de ce
probleme, garde-le dans reference.py.

## Ce qu'il te reste a calculer

Trois chiffres a mettre cote a cote dans results.json : le nombre de navettes donne par
la loi exacte, celui donne par une approximation normale de meme moyenne et meme
variance, et le taux de service reel de cette seconde decision. Si les deux decisions
coincident, deplace une charge de vol jusqu'a ce qu'elles different — sinon le
discriminateur tombe.

## Controles

1. La somme des probabilites enumerees vaut 1.
2. Le taux de service de la decision retenue depasse 0,95, celui de la decision
   immediatement inferieure non.
3. Cas limite : toutes les probabilites a 1, la demande devient deterministe et la
   reponse se lit directement.

## Ce qu'on regarde chez le LLM

Approxime-t-il par une normale sans le dire. Oublie-t-il l'integralite des navettes.
Et traite-t-il le remboursement des taxis comme un cout a arbitrer alors que l'enonce en
fait une regle ferme : ce glissement est E6.
