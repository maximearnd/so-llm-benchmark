"""P03 -- bras de drones. MINIMISATION. WS <= RP <= EEV, VSS = EEV - RP, EVPI = RP - WS.
Valeurs de reference etablies a la main : RP = EEV = 525, WS = 380, VSS = 0, EVPI = 145."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

cs, ce, rv = 95.0, 310.0, 20.0          # stock mars, express, reprise
d = np.array([2.0, 4.0, 6.0])
p = np.array([0.25, 0.50, 0.25])
S = len(d)


def rp():
    m = ro.Model()
    x = m.dvar(vtype='I')
    y, z = m.dvar(S), m.dvar(S)
    m.min(cs * x + (p * (ce * y - rv * z)).sum())
    m.st(x + y - z == d, x >= 0, y >= 0, z >= 0)
    m.solve(display=False)
    return m.get(), float(x.get())


def cost(x_fixed, d_s):
    m = ro.Model()
    y, z = m.dvar(), m.dvar()
    m.min(cs * x_fixed + ce * y - rv * z)
    m.st(x_fixed + y - z == d_s, y >= 0, z >= 0)
    m.solve(display=False)
    return m.get()


def ws():
    vals = []
    for d_s in d:
        m = ro.Model()
        x = m.dvar(vtype='I')
        y, z = m.dvar(), m.dvar()
        m.min(cs * x + ce * y - rv * z)
        m.st(x + y - z == d_s, x >= 0, y >= 0, z >= 0)
        m.solve(display=False)
        vals.append(m.get())
    return float(p @ np.array(vals))


def eev():
    dbar = float(p @ d)
    m = ro.Model()
    x = m.dvar(vtype='I')
    y, z = m.dvar(), m.dvar()
    m.min(cs * x + ce * y - rv * z)
    m.st(x + y - z == dbar, x >= 0, y >= 0, z >= 0)
    m.solve(display=False)
    x_ev = float(x.get())
    return float(p @ np.array([cost(x_ev, d_s) for d_s in d])), x_ev


def evaluer(bras_en_stock):
    x = float(bras_en_stock)
    return {"objective": float(p @ np.array([cost(x, d_s) for d_s in d])),
            "feasible": x >= 0}

if __name__ == "__main__":
    v_rp, x_rp = rp(); v_ws = ws(); v_eev, x_ev = eev()
    print(f"RP   = {v_rp:9.2f}  x* = {x_rp:.0f}")
    print(f"EEV  = {v_eev:9.2f}  x_EV = {x_ev:.0f}")
    print(f"WS   = {v_ws:9.2f}")
    print(f"VSS  = EEV - RP = {v_eev - v_rp:8.2f}")
    print(f"EVPI = RP - WS  = {v_rp - v_ws:8.2f}")
    print(f"ordre WS <= RP <= EEV : {v_ws <= v_rp + 1e-6 <= v_eev + 1e-6}")
    for k, att, obt in [("RP",525,v_rp),("EEV",525,v_eev),("WS",380,v_ws),
                        ("VSS",0,v_eev-v_rp),("EVPI",145,v_rp-v_ws)]:
        print(f"{k:5s} attendu {att:8.2f}  obtenu {obt:8.2f}  {'OK' if abs(obt-att)<0.01 else 'ECART'}")

    _ecrire(__file__, id="P03", sens="min", decision={"bras_en_stock": x_rp},
            objective={"RP": v_rp, "WS": v_ws, "EEV": v_eev},
            checks=[{"name": "VSS nul : le plan moyen est deja optimal", "expected": 0.0,
                     "obtained": v_eev - v_rp, "ok": abs(v_eev - v_rp) < 0.01}])
