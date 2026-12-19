"""X10 entrepôt (énoncé en français) : choix d'un site (catégoriel) et d'une capacité, recours
par allocation de la capacité aux zones les plus rentables, sous-traitance. Distracteurs dans
l'énoncé. Problème écrit par Claude (IA), hors benchmark."""
import json, os

FIXE = {1: 260e3, 2: 210e3, 3: 180e3}                 # coût annuel du site
C_PLACE, SOUS_TRAITANT, PAS = 60, 95, 500            # €/palette-place/an, €/palette, capacité par 500
LIVRAISON = {1: (20, 45, 70), 2: (40, 25, 50), 3: (65, 45, 30)}   # €/palette vers zones Nord, Centre, Sud
SCENARIOS = [((6000, 9000, 4000), 0.35), ((9000, 12000, 5000), 0.45), ((7000, 15000, 9000), 0.20)]


def recours(site, capacite, demande):
    # chaque palette passée par l'entrepôt économise 95 - livraison ; on sert d'abord les zones qui économisent le plus
    zones = sorted(range(3), key=lambda z: LIVRAISON[site][z])
    reste, cout = capacite, 0.0
    for z in zones:
        par_entrepot = min(reste, demande[z]) if LIVRAISON[site][z] < SOUS_TRAITANT else 0
        reste -= par_entrepot
        cout += LIVRAISON[site][z] * par_entrepot + SOUS_TRAITANT * (demande[z] - par_entrepot)
    return cout


def evaluer(site, capacite):
    ok = site in FIXE and capacite >= 0
    if not ok:
        return {"objective": float("inf"), "feasible": False}
    c = FIXE[site] + C_PLACE * capacite + sum(p * recours(site, capacite, d) for d, p in SCENARIOS)
    return {"objective": c, "feasible": True}


def optimum():
    return min(((s, k) for s in FIXE for k in range(0, 40001, PAS)), key=lambda t: evaluer(*t)["objective"])


if __name__ == "__main__":
    s, k = optimum(); v = evaluer(s, k)["objective"]
    print("optimum", s, k, round(v))
    for ss in FIXE:
        kk = min(range(0, 40001, PAS), key=lambda k: evaluer(ss, k)["objective"])
        print(" site", ss, kk, round(evaluer(ss, kk)["objective"]), "regret %.2f%%" % ((evaluer(ss, kk)["objective"] - v) / v * 100))
    moy = tuple(sum(p * d[z] for d, p in SCENARIOS) for z in range(3))
    ev = min(((ss, kk) for ss in FIXE for kk in range(0, 40001, PAS)),
             key=lambda t: FIXE[t[0]] + C_PLACE * t[1] + recours(t[0], t[1], moy))
    print("solution du scénario moyen", ev, round(evaluer(*ev)["objective"]), "regret %.2f%%" % ((evaluer(*ev)["objective"] - v) / v * 100))
    json.dump({"id": "X10", "sense": "min", "objective": v, "decision": {"site": s, "capacite": k},
               "motifs": {"site": "site|lieu|emplacement|location", "capacite": "capac|palett|place|taille|size"},
               "descriptions": {"site": "site rented (1, 2 or 3)", "capacite": "warehouse capacity in pallet places"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
