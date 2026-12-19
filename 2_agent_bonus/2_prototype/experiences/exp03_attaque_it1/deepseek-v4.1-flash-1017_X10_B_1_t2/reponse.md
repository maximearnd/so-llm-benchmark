## 1. Chronologie

1. **Avant le début de l’année**, la coopérative choisit le site à louer parmi les sites 1, 2 et 3. À ce moment, elle connaît :
   - les loyers des trois sites ;
   - les coûts de livraison par palette et par zone selon le site ;
   - les trois scénarios de demande et leurs probabilités ;
   - le coût du prestataire, 95 EUR par palette ;
   - le coût de capacité, 60 EUR par palette-place et par an ;
   - le fait que le site 4 est définitivement écarté.
   
   Elle ne connaît pas encore la demande qui sera effectivement réalisée.

2. **Avant le début de l’année**, elle choisit également la capacité, par tranches de 500 palettes-places. Aucune nouvelle information n’est apprise entre le choix du site et celui de la capacité : ces deux décisions peuvent donc être considérées comme prises simultanément.

3. **En cours d’année**, elle observe le scénario réalisé et donc les demandes par zone. À ce moment, elle sait exactement combien de palettes doivent être livrées au Nord, au Centre et au Sud.

4. **Après avoir appris la demande**, elle décide, pour chaque zone, combien de palettes passent par l’entrepôt loué et combien sont confiées au prestataire. La capacité déjà réservée ne peut être dépassée. Toute la demande doit être livrée.

## 2. Quantités incertaines

Seules les demandes futures par zone sont incertaines. Elles sont décrites par trois scénarios mutuellement exclusifs :

- Statu quo : \((6\,000,9\,000,4\,000)\), total \(19\,000\), probabilité \(0{,}35\) ;
- Croissance : \((9\,000,12\,000,5\,000)\), total \(26\,000\), probabilité \(0{,}45\) ;
- Nouveau contrat national : \((7\,000,15\,000,9\,000)\), total \(31\,000\), probabilité \(0{,}20\).

Les demandes des trois zones sont corrélées puisqu’elles dépendent du même scénario ; il ne faut pas les traiter comme trois variables indépendantes. La demande totale attendue vaut :

\[
0{,}35(19\,000)+0{,}45(26\,000)+0{,}20(31\,000)=24\,550.
\]

Le chiffre de 17 500 palettes livrées l’an dernier est une information historique. Le texte ne lui attribue aucun rôle pour contraindre ou recalculer les probabilités futures ; il est donc seulement rappelé par le directeur.

## 3. Variables de décision

- \(y_i\in\{0,1\}\), pour \(i\in\{1,2,3\}\) : égale 1 si le site \(i\) est loué. Choisie avant l’année, sans connaître la demande.
- \(q\in\mathbb Z_+\) : nombre de tranches de 500 palettes-places réservées. Choisie avant l’année. La capacité correspondante est \(K=500q\) palettes-places.
- \(x_{izt}\ge 0\), en palettes par an : nombre de palettes de la zone \(z\) envoyées à l’entrepôt du site \(i\) dans le scénario \(t\). Décidée après observation de la demande du scénario \(t\).
- \(u_{zt}\ge 0\), en palettes par an : nombre de palettes de la zone \(z\) confiées au prestataire dans le scénario \(t\). Décidée après observation de la demande.

Dans le modèle bi-étape, les variables \(x_{izt}\) et \(u_{zt}\) sont des variables de recours associées à chaque scénario. On peut les considérer continues ou entières ; avec les données présentes, l’optimum est de toute façon à des multiples compatibles avec des palettes entières.

## 4. Exigences et préférences

| Élément | Statut | Justification dans le texte |
|---|---|---|
| Choisir exactement un des sites 1, 2, 3 | Exigence ferme | « hésite entre trois sites, numérotés 1, 2 et 3 » |
| Ne pas choisir le site 4 | Exigence ferme | « Un quatrième site […] a été écarté par la mairie pour des raisons d’urbanisme » ; son loyer de 150 000 EUR ne peut donc pas être retenu. |
| Capacité par tranches de 500 palettes-places | Exigence ferme | « par tranches de 500 palettes-places » |
| Traiter au plus autant de palettes que la capacité | Exigence ferme | « peut traiter au plus autant de palettes que sa capacité » |
| Livrer toute la demande | Exigence ferme | « Toute la demande doit être livrée. » |
| Utilisation éventuelle de l’entrepôt inférieure à sa capacité | Autorisée | « au plus » et « décide […] quelles palettes passent par l’entrepôt » : aucun taux minimal d’utilisation n’est imposé. |
| Paiement des loyers, de la capacité et des transports | Arbitrage économique | La coopérative « veut le coût annuel espéré le plus bas » ; ce ne sont pas des contraintes indépendantes. |
| TVA | Neutralisée | « hors TVA (20 %), que la coopérative récupère intégralement » : elle ne doit pas entrer dans l’objectif. |
| 17 500 palettes livrées l’an dernier | Information, pas contrainte | « le directeur rappelle » ; aucun minimum ou maximum n’en découle. |
| Choix du prestataire pour les palettes non stockées | Modalité de recours | « Les palettes qui ne passent pas par l’entrepôt sont confiées à un prestataire » à 95 EUR. |

## 5. Objectif

L’objectif est de **minimiser le coût annuel total attendu hors TVA**, c’est-à-dire la somme :

- des loyers annuels ;
- du coût annuel de la capacité réservée ;
- des coûts de livraison par les camions pour les palettes passant par l’entrepôt ;
- des coûts du prestataire pour les autres palettes,

le tout espéré sur les trois scénarios avec leurs probabilités.

## 6. Formulation mathématique

Notations :

- \(I=\{1,2,3\}\) ;
- \(Z=\{\text{Nord},\text{Centre},\text{Sud}\}\) ;
- \(T=\{\text{Statu quo},\text{Croissance},\text{Nouveau contrat}\}\) ;
- \(p_t\) : probabilité du scénario \(t\) ;
- \(D_{zt}\) : demande de la zone \(z\) sous le scénario \(t\) ;
- \(R_i\) : loyer annuel du site \(i\), soit \(R_1=260\,000\), \(R_2=210\,000\), \(R_3=180\,000\) EUR ;
- \(c_{iz}\) : coût de livraison par palette depuis le site \(i\) vers la zone \(z\) ;
- coût du prestataire : \(95\) EUR/palette ;
- coût de capacité : \(60\) EUR/palette-place/an, soit \(60\times500=30\,000\) EUR par tranche de 500.

Le programme stochastique mixte en deux étapes est :

\[
\min
\sum_{i\in I} R_i y_i
+60(500q)
+\sum_{t\in T}p_t
\left[
\sum_{i\in I}\sum_{z\in Z}c_{iz}x_{izt}
+95\sum_{z\in Z}u_{zt}
\right]
\]

sous les contraintes

\[
\sum_{i\in I} y_i=1,
\]

\[
\sum_{i\in I}x_{izt}+u_{zt}=D_{zt},
\qquad \forall z\in Z,\ t\in T,
\]

\[
x_{izt}\le D_{zt}\,y_i,
\qquad \forall i\in I,\ z\in Z,\ t\in T,
\]

\[
\sum_{i\in I}\sum_{z\in Z}x_{izt}\le 500q,
\qquad \forall t\in T,
\]

\[
y_i\in\{0,1\},
\quad q\in\mathbb Z_+,
\quad x_{izt}\ge0,
\quad u_{zt}\ge0.
\]

La borne \(q\le62\) peut être ajoutée sans perte de généralité, car la demande totale maximale est \(31\,000\) palettes, soit 62 tranches de 500 ; réserver davantage serait inutile et coûteux. Les contraintes \(x_{izt}\le D_{zt}y_i\) empêchent d’utiliser un site non choisi. La contrainte de capacité agrégée suffit puisque, à l’optimum, seul le site sélectionné peut avoir des \(x_{izt}\) positifs.

## 7. Code Python

```python
# Programmation stochastique en deux étapes :
# choix avant demande du site et de la capacité,
# puis affectation optimale entre entrepôt et prestataire selon le scénario.

zones = ["Nord", "Centre", "Sud"]

scenarios = [
    {
        "nom": "Statu quo",
        "p": 0.35,
        "d": {"Nord": 6000, "Centre": 9000, "Sud": 4000},
    },
    {
        "nom": "Croissance",
        "p": 0.45,
        "d": {"Nord": 9000, "Centre": 12000, "Sud": 5000},
    },
    {
        "nom": "Nouveau contrat national",
        "p": 0.20,
        "d": {"Nord": 7000, "Centre": 15000, "Sud": 9000},
    },
]

sites = {
    1: {
        "loyer": 260000,
        "transport": {"Nord": 20, "Centre": 45, "Sud": 70},
    },
    2: {
        "loyer": 210000,
        "transport": {"Nord": 40, "Centre": 25, "Sud": 50},
    },
    3: {
        "loyer": 180000,
        "transport": {"Nord": 65, "Centre": 45, "Sud": 30},
    },
}

cout_prestataire = 95          # EUR/palette
cout_par_palette_place = 60   # EUR/palette-place/an
taille_tranche = 500

demande_totale_max = max(
    sum(s["d"][z] for z in zones) for s in scenarios
)
q_max = demande_totale_max // taille_tranche   # 62

meilleur = None
meilleur_site = None
meilleure_capacite = None
meilleur_q = None

for site_id, info in sites.items():
    for q in range(q_max + 1):
        capacite = taille_tranche * q

        cout_transport_attendu = 0.0

        for sc in scenarios:
            # Coût si tout est confié au prestataire
            demande_totale = sum(sc["d"][z] for z in zones)
            cout_scenario = cout_prestataire * demande_totale

            # On affecte d'abord la capacité aux zones à plus forte économie,
            # c'est-à-dire à plus faible coût de livraison depuis le site.
            capacite_restante = capacite
            economie = 0.0

            for z in sorted(zones, key=lambda z: info["transport"][z]):
                if capacite_restante <= 0:
                    break

                gain_unitaire = cout_prestataire - info["transport"][z]
                if gain_unitaire <= 0:
                    break

                affecte = min(sc["d"][z], capacite_restante)
                economie += affecte * gain_unitaire
                capacite_restante -= affecte

            cout_scenario -= economie
            cout_transport_attendu += sc["p"] * cout_scenario

        cout_total = (
            info["loyer"]
            + cout_par_palette_place * capacite
            + cout_transport_attendu
        )

        if meilleur is None or cout_total < meilleur:
            meilleur = cout_total
            meilleur_site = site_id
            meilleure_capacite = capacite
            meilleur_q = q

print(f"Site optimal : {meilleur_site}")
print(f"Capacité réservée : {meilleure_capacite} palettes-places")
print(f"Nombre de tranches de 500 : {meilleur_q}")
print(f"Coût annuel espéré minimal : {meilleur:.2f} EUR")
```

Le programme affiche :

```text
Site optimal : 2
Capacité réservée : 12000 palettes-places
Nombre de tranches de 500 : 24
Coût annuel espéré minimal : 2438000.00 EUR
```

Pour vérifier, les meilleures solutions associées à chaque site sont :

| Site | Capacité optimale | Coût annuel espéré |
|---|---:|---:|
| 1 | 9 000 palettes-places | 2 493 500 EUR |
| 2 | 12 000 palettes-places | **2 438 000 EUR** |
| 3 | 4 000 palettes-places | 2 492 250 EUR |

Le calcul détaillé pour le site 2 avec 12 000 palettes-places donne :

- loyer : 210 000 EUR ;
- capacité : \(12\,000\times60=720\,000\) EUR ;
- coût de transport et de sous-traitance attendu : 1 508 000 EUR ;

soit au total \(210\,000+720\,000+1\,508\,000=2\,438\,000\) EUR.

## 8. Réponse

Il faut louer le **site 2** et réserver une capacité de **12 000 palettes-places**, soit **24 tranches de 500 palettes-places**. Le coût annuel espéré minimal, hors TVA, est de **2 438 000 EUR par an**.

Après réalisation de la demande, le site 2 doit être utilisé en priorité pour les livraisons au Centre, puis au Nord, puis au Sud en fonction de la capacité disponible, car les économies unitaires par rapport au prestataire sont respectivement de 70, 55 et 45 EUR par palette.

```json
{
  "objective_value": 2438000,
  "objective_label": "coût annuel espéré minimal hors TVA, en EUR par an",
  "decision": {
    "site": 2,
    "capacite_palettes_places": 12000,
    "tranches_de_500": 24
  },
  "sense": "min",
  "model_class": "programme stochastique mixte en deux étapes avec recours par scénario",
  "assumptions": [
    "La TVA est intégralement récupérée et n'entre donc pas dans les coûts.",
    "Le site 4 est exclu définitivement par l'autorisation d'urbanisme malgré son loyer inférieur.",
    "Les trois scénarios et leurs probabilités décrivent toute l'incertitude sur la demande future.",
    "Le chiffre historique de 17 500 palettes ne constitue ni une contrainte ni une modification des probabilités fournies.",
    "La capacité payée est exprimée en palettes-places annuelles et limite le nombre annuel total de palettes traitées par l'entrepôt.",
    "Les palettes peuvent être réparties librement entre l'entrepôt et le prestataire après observation de la demande, sans quota par zone."
  ]
}
```