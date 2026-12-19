"""P12 -- surbooking couchettes. MAXIMISATION, decision entiere unidimensionnelle.
Enumeration exacte : le probleme n'est pas un LP, l'objectif est concave lineaire par
morceaux en b, donc le balayage est a la fois exact et lisible.
Reference a la main : b* = 19, soit 331 billets, profit 29 015 EUR contre 27 768 sans surbooking."""
import numpy as np
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

PRIX, PENALITE, COUCHETTES = 89.0, 240.0, 312
xi = np.array([8, 14, 19, 23, 28, 33, 41], dtype=float)
p = np.array([0.10, 0.15, 0.20, 0.20, 0.15, 0.12, 0.08])


def profit(b):
    return PRIX * (COUCHETTES + b) - PENALITE * float(p @ np.maximum(0.0, b - xi))


def evaluer(billets_surbookes):
    b = int(round(billets_surbookes))
    return {"objective": profit(b), "feasible": bool(b >= 0)}

if __name__ == "__main__":
    bs = np.arange(0, 51)
    vals = np.array([profit(b) for b in bs])
    b_star = int(bs[int(np.argmax(vals))])
    print(f"b* = {b_star}  soit {COUCHETTES + b_star} billets   profit = {profit(b_star):.2f}")
    print(f"sans surbooking (b = 0)            profit = {profit(0):.2f}")
    print(f"gain du surbooking                        = {profit(b_star) - profit(0):.2f}")
    print("\nfractile critique : on vend tant que P(xi <= b) < 89/329 = "
          f"{PRIX/(PRIX+PENALITE):.4f}")
    cum = 0.0
    for x, pr in zip(xi, p):
        print(f"  P(xi <= {int(x):2d}) = {cum:.2f}   {'vend encore' if cum < PRIX/(PRIX+PENALITE) else 'arrete'}")
        cum += pr
    print("\nvoisinage de l'optimum :")
    for b in range(b_star - 3, b_star + 4):
        print(f"  b = {b:2d}  profit = {profit(b):10.2f}{'   <-- optimum' if b == b_star else ''}")
    for k, att, obt in [("b*", 19, b_star), ("billets", 331, COUCHETTES + b_star),
                        ("profit", 29015, profit(b_star)), ("profit b=0", 27768, profit(0))]:
        print(f"{k:11s} attendu {att:9.2f}  obtenu {float(obt):9.2f}  {'OK' if abs(float(obt)-att)<0.5 else 'ECART'}")

    _ecrire(__file__, id="P12", sens="max",
            decision={"billets_surbookes": b_star, "billets_vendus": COUCHETTES + b_star},
            checks=[{"name": "profit recalcule a la main", "expected": 29015,
                     "obtained": profit(b_star), "ok": abs(profit(b_star) - 29015) < 0.5},
                    {"name": "le surbooking ameliore le profit", "expected": True,
                     "obtained": profit(b_star) > profit(0),
                     "ok": bool(profit(b_star) > profit(0))},
                    {"name": "fractile critique respecte", "expected": True,
                     "obtained": float(p[xi <= b_star].sum()),
                     "ok": bool(p[xi < b_star].sum() < PRIX / (PRIX + PENALITE))}],
            notes="Newsvendor a fractile inverse ; pas de recours, donc pas de RP/WS/EEV.")
