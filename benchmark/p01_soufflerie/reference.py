"""P01 -- soufflerie. MINIMISATION. Reference a la main :
RP = 54 560 en (14, 10), EEV = 56 580 en (15, 8), WS = 47 800, VSS = 2 020, EVPI = 6 760."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

c1, c2 = 1800.0, 2600.0                 # reservation subsonique / transonique
s1, s2 = 4200.0, 5600.0                 # sous-traitance
b1, b2 = 600.0, 900.0                   # remboursement creneau rendu
d1 = np.array([12.0, 12.0, 18.0, 18.0])
d2 = np.array([6.0, 10.0, 6.0, 10.0])
p = np.array([0.30, 0.20, 0.20, 0.30])
S = len(p)


def _second(m, x1, x2, D1, D2, n):
    c = m.dvar(n); v1, v2 = m.dvar(n), m.dvar(n); r1, r2 = m.dvar(n), m.dvar(n)
    m.st(x1 + c == D1 - v1 + r1)
    m.st(x2 - c == D2 - v2 + r2)
    m.st(c <= x2, c >= 0, v1 >= 0, v2 >= 0, r1 >= 0, r2 >= 0)
    return v1, v2, r1, r2


def rp():
    m = ro.Model()
    x1, x2 = m.dvar(vtype='I'), m.dvar(vtype='I')
    v1, v2, r1, r2 = _second(m, x1, x2, d1, d2, S)
    m.min(c1 * x1 + c2 * x2 + (p * (s1 * v1 + s2 * v2 - b1 * r1 - b2 * r2)).sum())
    m.st(x1 >= 0, x2 >= 0)
    m.solve(display=False)
    return m.get(), (float(x1.get()), float(x2.get()))


def cost(xf1, xf2, D1, D2):
    m = ro.Model()
    v1, v2, r1, r2 = _second(m, xf1, xf2, np.array([D1]), np.array([D2]), 1)
    m.min(c1 * xf1 + c2 * xf2 + s1 * v1.sum() + s2 * v2.sum() - b1 * r1.sum() - b2 * r2.sum())
    m.solve(display=False)
    return m.get()


def ws():
    vals = []
    for D1, D2 in zip(d1, d2):
        m = ro.Model()
        x1, x2 = m.dvar(vtype='I'), m.dvar(vtype='I')
        v1, v2, r1, r2 = _second(m, x1, x2, np.array([D1]), np.array([D2]), 1)
        m.min(c1 * x1 + c2 * x2 + s1 * v1.sum() + s2 * v2.sum() - b1 * r1.sum() - b2 * r2.sum())
        m.st(x1 >= 0, x2 >= 0)
        m.solve(display=False)
        vals.append(m.get())
    return float(p @ np.array(vals)), vals


def eev():
    D1b, D2b = float(p @ d1), float(p @ d2)
    m = ro.Model()
    x1, x2 = m.dvar(vtype='I'), m.dvar(vtype='I')
    v1, v2, r1, r2 = _second(m, x1, x2, np.array([D1b]), np.array([D2b]), 1)
    m.min(c1 * x1 + c2 * x2 + s1 * v1.sum() + s2 * v2.sum() - b1 * r1.sum() - b2 * r2.sum())
    m.st(x1 >= 0, x2 >= 0)
    m.solve(display=False)
    xe = (float(x1.get()), float(x2.get()))
    annonce = m.get()
    return float(p @ np.array([cost(xe[0], xe[1], a, b) for a, b in zip(d1, d2)])), xe, annonce


def evaluer(creneaux_subsonique, creneaux_transonique):
    """Cout vrai d'une decision de premier etage sous le modele de reference."""
    x1, x2 = float(creneaux_subsonique), float(creneaux_transonique)
    vals = [cost(x1, x2, a, b) for a, b in zip(d1, d2)]
    return {"objective": float(p @ np.array(vals)), "feasible": x1 >= 0 and x2 >= 0}

if __name__ == "__main__":
    v_rp, x_rp = rp(); v_ws, ws_each = ws(); v_eev, x_ev, annonce = eev()
    print(f"RP   = {v_rp:9.2f}  x* = {x_rp}")
    print(f"EEV  = {v_eev:9.2f}  x_EV = {x_ev}  (le modele EV annonce {annonce:.2f})")
    print(f"WS   = {v_ws:9.2f}  par scenario = {[round(a,1) for a in ws_each]}")
    print(f"VSS  = EEV - RP = {v_eev - v_rp:8.2f}")
    print(f"EVPI = RP - WS  = {v_rp - v_ws:8.2f}")
    print(f"ordre WS <= RP <= EEV : {v_ws <= v_rp + 1e-6 <= v_eev + 1e-6}")
    for k, att, obt in [("RP",54560,v_rp),("EEV",56580,v_eev),("WS",47800,v_ws),
                        ("VSS",2020,v_eev-v_rp),("EVPI",6760,v_rp-v_ws)]:
        print(f"{k:5s} attendu {att:9.2f}  obtenu {obt:9.2f}  {'OK' if abs(obt-att)<0.01 else 'ECART'}")

    _ecrire(__file__, id="P01", sens="min",
            decision={"creneaux_subsonique": x_rp[0], "creneaux_transonique": x_rp[1]},
            objective={"RP": v_rp, "WS": v_ws, "EEV": v_eev},
            checks=[{"name": "RP recalcule a la main", "expected": 54560, "obtained": v_rp,
                     "ok": abs(v_rp - 54560) < 0.01},
                    {"name": "le plan EV annonce moins qu'il ne livre", "expected": True,
                     "obtained": annonce < v_eev, "ok": bool(annonce < v_eev)}])
