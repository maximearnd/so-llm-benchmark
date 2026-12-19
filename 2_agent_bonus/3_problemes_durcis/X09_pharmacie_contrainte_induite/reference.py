"""X09 pharmacie : recours absent dans un scénario (grève), exigence ferme de servir tous les
patients -> contrainte induite sur le premier niveau. Problème écrit par Claude (IA), hors
benchmark."""
import json, os

C_COMMANDE, C_VOISIN, VOISIN_MAX, C_URGENCE = 200, 350, 100, 600
# (demande en boîtes, probabilité, grève : pas de livraison d'urgence)
S = [(800, 0.55, False), (1100, 0.30, False), (1300, 0.15, True)]


def recours(x, d, greve):
    manque = max(0, d - x)
    voisin = min(VOISIN_MAX, manque)
    reste = manque - voisin
    if greve and reste > 0:
        return None                      # patients non servis : interdit
    return C_VOISIN * voisin + C_URGENCE * reste


def evaluer(boites):
    rs = [(p, recours(boites, d, g)) for d, p, g in S]
    ok = boites >= 0 and all(r is not None for _, r in rs)
    cout = C_COMMANDE * boites + sum(p * (r if r is not None else C_URGENCE * max(0, d - boites))
                                     for (p, r), (d, _, _) in zip(rs, S))
    return {"objective": cout, "feasible": ok}


def optimum():
    return min((x for x in range(0, 2001, 10) if evaluer(x)["feasible"]), key=lambda x: evaluer(x)["objective"])


if __name__ == "__main__":
    x = optimum(); v = evaluer(x)["objective"]
    print("optimum", x, v)
    libre = min(range(0, 2001, 10), key=lambda x: evaluer(x)["objective"])
    print("piège : grève traitée comme les autres scénarios ->", libre, evaluer(libre))
    print("piège : oubli du voisin -> 1300", evaluer(1300))
    json.dump({"id": "X09", "sense": "min", "objective": v, "decision": {"boites": x},
               "motifs": {"boites": "box|order|quantit|stock|purchas"},
               "pieges": {"greve_comme_penalite": libre, "oubli_voisin": 1300},
               "descriptions": {"boites": "boxes ordered for the quarter"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
