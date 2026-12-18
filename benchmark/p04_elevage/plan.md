# P04 — ce qu'il reste a faire

**A supprimer avant de zipper le paquet.**

## Le modele a ecrire

Premier etage : trois surfaces, somme bornee par 300 hectares.

Second etage par scenario : pour le lait et l'agneau, trois variables chacun — tonnes
vendues sous contrat, tonnes vendues au marche, tonnes rachetees ; pour le bœuf, une
seule vente.

Contrainte de bilan par produit engage et par scenario : production plus rachat egale
somme des ventes, avec la vente sous contrat bornee par le volume engage. Ecris-la en
egalite plutot qu'en inegalite : tout ce qui est produit part quelque part.

## Ce qu'il te reste a faire

Tout le calcul, je n'ai pas calibre ce probleme. Resous-le, puis verifie quatre choses :

1. Aucun atelier ne tombe a zero hectare.
2. L'engagement lait est depasse dans la bonne annee et pas dans la mauvaise, sinon le
   palier ne sert a rien.
3. Le rachat est utilise dans la mauvaise annee seulement.
4. La solution stochastique alloue plus de surface aux ateliers engages que la solution
   moyenne : c'est la couverture contre le rachat, et c'est l'enseignement du probleme.

Reperes de calibrage, en annee ordinaire : 158 hectares de lait remplissent l'engagement
de 1 500 tonnes, 84 hectares d'agneau remplissent les 32 tonnes, il reste une soixantaine
d'hectares pour le bœuf. Marges a l'hectare sous contrat : agneau 1 662 EUR, lait
1 460 EUR, bœuf 1 245 EUR. Si l'un de ces ordres te gene, deplace un prix et recalcule.

## Controles

1. Ordre EEV <= RP <= WS (maximisation, l'ordre s'inverse).
2. Recalcul a la main du scenario ordinaire.
3. Cas limite : rendements deterministes, EVPI et VSS doivent tomber a zero.
4. Cas limite : prix de rachat ramene au prix contrat, la couverture doit disparaitre.

## Ce qu'on regarde chez le LLM

Produit-il trois variables par produit engage. L'erreur attendue est d'en mettre une
seule, a prix moyen, ce qui gomme a la fois le palier et le rachat et surestime le
profit. Deuxieme erreur attendue : traiter l'engagement comme une contrainte dure, donc
rendre le modele infaisable dans la mauvaise annee au lieu d'acheter.
