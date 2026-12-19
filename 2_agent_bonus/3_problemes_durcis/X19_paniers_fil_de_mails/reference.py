"""X19 paniers : fil de mails avec corrections (capacité des racks, tarif et plafond du
coursier), unités mélangées (loyer mensuel, décisions hebdomadaires, trimestre de 13
semaines), capacité exprimée en tournées. Problème écrit par Claude (IA), hors benchmark."""
import json, os

LOYER_MOIS, MOIS, SEMAINES = 3800, 3, 13
CAP_SEMAINE = 2 * 5 * 50                # 2 tournées/jour, 5 jours, racks de 50 paniers (corrigé)
COURSIER, COURSIER_MAX, ANNULATION = 6.5, 300, 9 + 2
S = [(800, 0.5), (1100, 0.3), (1500, 0.2)]   # paniers par semaine, même niveau tout le trimestre


def semaine(v, d, cap=CAP_SEMAINE, prix=COURSIER, plafond=COURSIER_MAX):
    manque = max(0, d - cap * v)
    c = min(plafond, manque)
    return prix * c + ANNULATION * (manque - c)


def evaluer(camionnettes, **k):
    c = LOYER_MOIS * MOIS * camionnettes + SEMAINES * sum(p * semaine(camionnettes, d, **k) for d, p in S)
    return {"objective": c, "feasible": camionnettes >= 0}


def optimum(**k):
    return min(range(0, 10), key=lambda v: evaluer(v, **k)["objective"])


if __name__ == "__main__":
    v = optimum(); c = evaluer(v)["objective"]
    print("optimum", v, c, [(x, evaluer(x)["objective"]) for x in range(1, 6)])
    vi = optimum(prix=6, plafond=10**9); print("piège : premier mail seulement (6 EUR, pas de plafond)", vi,
          "regret %.2f%%" % ((evaluer(vi)["objective"] - c) / c * 100))
    json.dump({"id": "X19", "sense": "min", "objective": c, "decision": {"camionnettes": v},
               "motifs": {"camionnettes": "van|vehic|truck|lease"},
               "descriptions": {"camionnettes": "vans leased for the quarter"},
               "pieges": {"corrections_ignorees": vi},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
