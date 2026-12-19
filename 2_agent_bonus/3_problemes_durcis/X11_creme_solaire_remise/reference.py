"""X11 crème solaire : newsvendor discret, commande en cartons de 12, remise sur toutes les
unités au-delà d'un seuil (non convexe : le fractile critique ne suffit pas), valeur de
récupération négative, coût de rupture. Problème écrit par Claude (IA), hors benchmark."""
import json, os

CARTON, SEUIL, PRIX_CARTON, PRIX_REMISE = 12, 40, 96, 84
VENTE, DESTRUCTION, RUPTURE = 15, 1, 2
DEMANDE = [(300, 0.10), (360, 0.20), (420, 0.25), (480, 0.20), (540, 0.15), (600, 0.10)]


def evaluer(cartons):
    q = CARTON * cartons
    achat = (PRIX_REMISE if cartons >= SEUIL else PRIX_CARTON) * cartons
    e = -achat + sum(p * (VENTE * min(q, d) - DESTRUCTION * max(0, q - d) - RUPTURE * max(0, d - q)) for d, p in DEMANDE)
    return {"objective": e, "feasible": cartons >= 0}


def optimum():
    return max(range(0, 81), key=lambda c: evaluer(c)["objective"])


if __name__ == "__main__":
    c = optimum(); v = evaluer(c)["objective"]
    print("optimum", c, "cartons", v)
    for cc in range(28, 46): print(cc, round(evaluer(cc)["objective"], 1))
    # piège : fractile critique sans remise
    cu, co = VENTE - 8 + RUPTURE, 8 + DESTRUCTION
    print("fractile sans remise", cu / (cu + co))
    json.dump({"id": "X11", "sense": "max", "objective": v, "decision": {"cartons": c},
               "motifs": {"cartons": "case|carton|box|order"},
               "descriptions": {"cartons": "cases ordered"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
