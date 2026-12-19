"""X08 ferries : probabilité de panne qui dépend de la décision (incertitude endogène), pannes
indépendantes (loi binomiale), recours par moteurs de rechange. Problème écrit par Claude (IA),
hors benchmark."""
import json, os
from math import comb

N, P0, FACTEUR = 4, 0.40, 0.6
C_EQUIPE, C_MOTEUR, C_AFFRETEMENT = 20e3, 35e3, 160e3


def evaluer(equipes, moteurs):
    p = P0 * FACTEUR ** equipes
    c = C_EQUIPE * equipes + C_MOTEUR * moteurs + sum(
        comb(N, k) * p ** k * (1 - p) ** (N - k) * C_AFFRETEMENT * max(0, k - moteurs) for k in range(N + 1))
    return {"objective": c, "feasible": equipes >= 0 and moteurs >= 0}


def optimum():
    return min(((e, m) for e in range(10) for m in range(N + 1)), key=lambda t: evaluer(*t)["objective"])


if __name__ == "__main__":
    e, m = optimum(); v = evaluer(e, m)["objective"]
    print("optimum", e, m, round(v))
    print("sans équipe, meilleur", min((evaluer(0, k)["objective"], k) for k in range(N + 1)))
    print("piège espérance (1 équipe, 1 moteur)", round(evaluer(1, 1)["objective"]), "regret %.1f%%" % ((evaluer(1, 1)["objective"] - v) / v * 100))
    json.dump({"id": "X08", "sense": "min", "objective": v, "decision": {"equipes": e, "moteurs": m},
               "motifs": {"equipes": "crew|maint", "moteurs": "spare|engine"},
               "pieges": {"pannes_en_esperance": [1, 1], "probabilite_fixe": "pas d'équipe"},
               "descriptions": {"equipes": "extra maintenance crews hired", "moteurs": "spare engines bought"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
