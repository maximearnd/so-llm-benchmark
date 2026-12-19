"""X01 station de ski : problème durci pour tester l'agent (pas une carte du benchmark).
Écrit avec Claude (IA), déclaré comme tel. Deux méthodes indépendantes :
  1. énumération exhaustive de la politique (canons, puis moniteurs selon décembre, puis
     intérimaires selon l'affluence) ;
  2. équivalent déterministe en MILP (scipy.optimize.milp) sur l'arbre à 4 feuilles.
Écrit reference.json. Lancer : python reference.py
"""
import json
import os

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

C_CANON, MARGE_JOUR, PART_LECON, MARGE_LECON = 14000, 10, 0.15, 30
CAP, C_DEC, C_AGENCE = 600, 6000, 10500
BASE = {"busy": 50000, "quiet": 20000}
P_DEC = {"good": 0.5, "poor": 0.5}
P_HIVER = {"good": {"busy": 0.8, "quiet": 0.2}, "poor": {"busy": 0.2, "quiet": 0.8}}
PART_HAUT, PARTS_CANON = 0.38, [0.14, 0.12, 0.10, 0.08, 0.06, 0.05, 0.04, 0.03]
XMAX, YMAX = 8, 40
FEUILLES = [(d, h) for d in P_DEC for h in P_HIVER[d]]


def jours(x, d, h):
    return BASE[h] * (1.0 if d == "good" else PART_HAUT + sum(PARTS_CANON[:x]))


def marge_feuille(x, y, d, h):
    """Meilleure marge de la feuille (d, h), intérimaires choisis au mieux."""
    j = jours(x, d, h)
    return max(MARGE_JOUR * j + MARGE_LECON * min(PART_LECON * j, CAP * (y + z)) - C_DEC * y - C_AGENCE * z
               for z in range(YMAX))


def evaluer(canons, moniteurs_bonne_neige, moniteurs_mauvaise_neige):
    """Marge espérée d'une politique : canons en novembre, moniteurs selon la neige de décembre."""
    x = int(round(canons))
    y = {"good": int(round(moniteurs_bonne_neige)), "poor": int(round(moniteurs_mauvaise_neige))}
    ok = 0 <= x <= XMAX and min(y.values()) >= 0
    val = -C_CANON * x + sum(P_DEC[d] * P_HIVER[d][h] * marge_feuille(x, y[d], d, h) for d, h in FEUILLES)
    return {"objective": float(val), "feasible": bool(ok)}


def par_enumeration():
    best = None
    for x in range(XMAX + 1):
        y = {d: max(range(YMAX), key=lambda yy: sum(P_HIVER[d][h] * marge_feuille(x, yy, d, h) for h in P_HIVER[d]))
             for d in P_DEC}
        v = evaluer(x, y["good"], y["poor"])["objective"]
        if best is None or v > best[0] + 1e-9:
            best = (v, x, y)
    return best


def par_milp():
    """Variables : u_k (k=1..8, canon k installé, binaire), y_d (2), z_dh (4), l_dh (4 leçons données).
    Jours dans (d,h) linéaires en u : jours = BASE[h]*(PART_HAUT + sum PARTS_CANON[k] u_k) si poor."""
    nu, D = len(PARTS_CANON), list(P_DEC)
    iu = list(range(nu)); iy = {d: nu + i for i, d in enumerate(D)}
    iz = {f: nu + 2 + i for i, f in enumerate(FEUILLES)}; il = {f: nu + 6 + i for i, f in enumerate(FEUILLES)}
    n = nu + 10
    c = np.zeros(n)  # milp minimise : on minimise -marge
    for k in iu:
        c[k] += C_CANON
    for d in D:
        c[iy[d]] += P_DEC[d] * C_DEC
    const = 0.0
    for f in FEUILLES:
        d, h = f; p = P_DEC[d] * P_HIVER[d][h]
        c[iz[f]] += p * C_AGENCE
        c[il[f]] -= p * MARGE_LECON
        if d == "good":
            const += p * MARGE_JOUR * BASE[h]
        else:
            const += p * MARGE_JOUR * BASE[h] * PART_HAUT
            for k in iu:
                c[k] -= p * MARGE_JOUR * BASE[h] * PARTS_CANON[k]
    A, lo, hi = [], [], []
    for f in FEUILLES:
        d, h = f
        r = np.zeros(n); r[il[f]] = 1; r[iy[d]] -= CAP; r[iz[f]] -= CAP
        A.append(r); lo.append(-np.inf); hi.append(0)             # leçons <= capacité
        r = np.zeros(n); r[il[f]] = 1
        rhs = PART_LECON * BASE[h] * (1.0 if d == "good" else PART_HAUT)
        if d == "poor":
            for k in iu:
                r[k] -= PART_LECON * BASE[h] * PARTS_CANON[k]
        A.append(r); lo.append(-np.inf); hi.append(rhs)          # leçons <= demande
    for k in range(nu - 1):  # canons dans l'ordre annoncé (sans perte : parts décroissantes)
        r = np.zeros(n); r[k] = -1; r[k + 1] = 1; A.append(r); lo.append(-np.inf); hi.append(0)
    integ = np.ones(n); integ[[il[f] for f in FEUILLES]] = 0
    ub = np.full(n, np.inf); ub[iu] = 1
    res = milp(c, constraints=LinearConstraint(np.array(A), lo, hi), integrality=integ, bounds=Bounds(0, ub))
    x = int(round(sum(res.x[iu])))
    return const - res.fun, x, {d: int(round(res.x[iy[d]])) for d in D}


if __name__ == "__main__":
    v1, x1, y1 = par_enumeration()
    v2, x2, y2 = par_milp()
    print(f"énumération : {x1} canons, moniteurs {y1}, marge espérée {v1:,.2f}")
    print(f"MILP        : {x2} canons, moniteurs {y2}, marge espérée {v2:,.2f}")
    assert (x1, y1) == (x2, y2) and abs(v1 - v2) < 1e-3, "les deux méthodes divergent"
    # pièges, évalués sous le vrai modèle
    nonadapt = max(((x, y) for x in range(XMAX + 1) for y in range(YMAX)),
                   key=lambda t: evaluer(t[0], t[1], t[1])["objective"])
    v_na = evaluer(nonadapt[0], nonadapt[1], nonadapt[1])["objective"]
    print(f"piège « même nombre de moniteurs quelle que soit la neige » : {nonadapt}, regret {(v1 - v_na) / v1:.2%}")
    ref = {"id": "X01", "sense": "max", "objective": v1,
           "decision": {"canons": x1, "moniteurs_bonne_neige": y1["good"], "moniteurs_mauvaise_neige": y1["poor"]},
           "motifs": {"canons": "cannon|snow.?gun|snowmak",
                      "moniteurs_bonne_neige": "instruct.*(good|snowy|white|plenty|abundant|heavy)|(good|snowy)[^/]*instruct",
                      "moniteurs_mauvaise_neige": "instruct.*(poor|bad|dry|thin|light|low|little)|(poor|bad|dry)[^/]*instruct",
                      "_un_seul_nombre": "instruct"},
           "pieges": {"moniteurs_non_adaptes": {"decision": nonadapt, "regret": (v1 - v_na) / v1}},
           "verifie_par": ["enumeration", "milp"], "auteur": "Claude (IA), déclaré"}
    json.dump(ref, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w",
                        encoding="utf-8"), indent=2, ensure_ascii=False)
    print("reference.json écrit")
