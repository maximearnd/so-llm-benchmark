"""P06 -- stock du matin d'une station de velos. MINIMISATION sous contrainte en probabilite.
min 0,90 x  s.c.  P(xi <= x) >= 0,90,  x entier dans [0, 34].
Deux ecritures : lecture directe du quantile empirique, et formulation scenario-binaires
(big-M), inutile ici mais c'est elle qu'on reutilise sur P07 et P08."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

COUT, DOCKS, EPS = 0.90, 34, 0.10
xi = np.array([19,23,17,26,21,30,22,18,25,24,20,28,16,27,23,21,29,19,24,22,
               26,31,18,25,20,23,27,22,24,21], dtype=float)
N = len(xi)


def quantile_direct(eps=EPS):
    """Plus petit x entier tel que P(xi <= x) >= 1 - eps, loi empirique."""
    for x in range(0, DOCKS + 1):
        if (xi <= x).mean() >= 1 - eps - 1e-12:
            return x
    return None


def quantile_binaires(eps=EPS):
    """Meme chose par MILP : z_s = 1 autorise la violation du scenario s."""
    M = float(xi.max()) + 1
    m = ro.Model()
    x = m.dvar(vtype='I')
    z = m.dvar(N, vtype='B')
    m.min(COUT * x)
    m.st(xi - x <= M * z, z.sum() <= np.floor(eps * N), x >= 0, x <= DOCKS)
    m.solve(display=False)
    return int(round(float(x.get())))


def evaluer(velos):
    x = int(round(velos))
    service = float((xi <= x).mean())
    return {"objective": COUT * x, "service": service,
            "feasible": bool(0 <= x <= DOCKS and service >= 1 - EPS - 1e-12)}

if __name__ == "__main__":
    x_star = quantile_direct()
    x_milp = quantile_binaires()
    moyenne = int(np.ceil(xi.mean()))
    print(f"x* = {x_star} velos   cout = {COUT * x_star:.2f} EUR/jour")
    print(f"   verification MILP scenario-binaires : {x_milp}"
          f"   {'OK' if x_milp == x_star else 'ECART'}")
    print(f"   matins rates avec x* : {(xi > x_star).sum()} / {N}"
          f"  soit {(xi > x_star).mean():.1%}  (plafond 10 %)")
    print(f"   avec x* - 1 = {x_star-1} : {(xi > x_star-1).sum()} / {N}"
          f"  soit {(xi > x_star-1).mean():.1%}  -> regle violee"
          f"  {'OK' if (xi > x_star-1).mean() > EPS else 'ECART'}")
    print(f"\nle piege du quantile inverse : P(xi <= x) >= 0,10 donnerait "
          f"x = {quantile_direct(eps=0.90)}  (E6)")
    print(f"le piege de la moyenne       : moyenne = {xi.mean():.2f} -> x = {moyenne}"
          f"   service reel {(xi <= moyenne).mean():.1%}  (E1)")
    print(f"ecart de cout entre quantile et moyenne : "
          f"{COUT * (x_star - moyenne):.2f} EUR/jour")
    print(f"\ncas limite, service a 50 % : x = {quantile_direct(eps=0.50)}"
          f"   mediane = {np.median(xi):.1f}")

    _ecrire(__file__, id="P06", sens="min", decision={"velos": x_star},
            checks=[{"name": "quantile direct et MILP concordent", "expected": x_star,
                     "obtained": x_milp, "ok": x_milp == x_star},
                    {"name": "au plus 10 % de matins rates", "expected": True,
                     "obtained": float((xi > x_star).mean()),
                     "ok": bool((xi > x_star).mean() <= EPS + 1e-12)},
                    {"name": "le stock inferieur viole la regle", "expected": True,
                     "obtained": float((xi > x_star - 1).mean()),
                     "ok": bool((xi > x_star - 1).mean() > EPS)}],
            notes="Contrainte en probabilite individuelle : ni recours, ni RP/WS/EEV.")
