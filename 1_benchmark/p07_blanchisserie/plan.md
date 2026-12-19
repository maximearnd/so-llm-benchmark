# P07 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Quatre variables entieres. Une seule contrainte en probabilite, portant sur
l'intersection des quatre evenements.

Trois formulations a mettre dans reference.tex, dans cet ordre :

1. **Exacte par independance** : le produit des quatre probabilites marginales doit
   atteindre 0,90, soit 0,974 chacune. Avec des lois uniformes discretes, chaque
   marginale se calcule a la main.
2. **Bonferroni** : chaque marginale a 1 - 0,10/4 = 0,975. Conservatrice, donc le cout
   obtenu est superieur ou egal a celui de la formulation exacte. L'ecart entre les deux
   est un resultat a rapporter.
3. **Scenarios et binaires** : tirer N echantillons, une binaire par echantillon,
   big-M, somme des binaires bornee. Utile pour verifier les deux premieres.

## Ce qu'il te reste a calculer

Les quatre quantites commandees pour chaque formulation, leur cout, et le taux de
reussite conjoint simule sur un grand echantillon. C'est ce dernier chiffre qui prouve
que ta reference est bonne.

## Controles

1. Simulation hors echantillon : taux de reussite conjoint superieur ou egal a 0,90.
2. Formulation Bonferroni au moins aussi chere que l'exacte.
3. Cas limite : un seul hopital, jointe et individuelle doivent coincider.

## Ce qu'on regarde chez le LLM

Traite-t-il la jointe comme quatre individuelles a 90 %. C'est l'erreur la plus probable
du lot, elle est facile a mesurer, et sa consequence est chiffrable : taux reel 65,6 %
contre 90 % exiges.
