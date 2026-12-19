"""X17 paella : données censurées. Les ventes passées sont plafonnées par les portions
préparées ; la vraie demande = ventes + clients refoulés (compteur de file). Newsvendor
discret sur 12 matchs équiprobables. Problème écrit par Claude (IA), hors benchmark."""
import json, os

COUT, PRIX, PAS = 4.0, 11.0, 10
DEMANDE = [240, 310, 275, 360, 220, 330, 295, 380, 260, 345, 300, 405]
PREPARE = [300] * 6 + [340] * 6
VENDU = [min(d, q) for d, q in zip(DEMANDE, PREPARE)]
REFOULE = [max(0, d - q) for d, q in zip(DEMANDE, PREPARE)]


def evaluer(portions, demande=DEMANDE):
    e = sum(PRIX * min(portions, d) for d in demande) / len(demande) - COUT * portions
    return {"objective": e, "feasible": portions >= 0}


def optimum(demande=DEMANDE):
    return max(range(0, 601, PAS), key=lambda q: evaluer(q, demande)["objective"])


if __name__ == "__main__":
    q = optimum(); v = evaluer(q)["objective"]
    qc = optimum(VENDU)
    print("optimum", q, v, "| avec les ventes seules", qc, "regret %.2f%%" % ((v - evaluer(qc)["objective"]) / v * 100))
    print([(x, round(evaluer(x)["objective"], 1)) for x in range(300, 361, 10)])
    json.dump({"id": "X17", "sense": "max", "objective": v, "decision": {"portions": q},
               "motifs": {"portions": "portion|prepar|cook|quantit"},
               "descriptions": {"portions": "paella portions to prepare for the next game"},
               "pieges": {"ventes_censurees": qc},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
