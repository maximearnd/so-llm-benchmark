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