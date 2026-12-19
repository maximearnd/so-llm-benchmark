"""P15 -- microcentrale. MINIMISATION. Reference a la main : RP = EEV = WS = 16 000, VSS = EVPI = 0."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

cr, ca, pv = 14.0, 95.0, 9.0            # reservation, achat gros, revente marche
D, XMAX = 600.0, 600.0
sigma = np.array([0.70, 0.90, 1.00])
p = np.array([1/3, 1/3, 1/3])
S = len(sigma)


def rp():
    m = ro.Model()
    x = m.dvar()
    a, v = m.dvar(S), m.dvar(S)
    m.min(cr * x + (p * (ca * a - pv * v)).sum())
    m.st(sigma * x + a - v == D, x >= 0, x <= XMAX, a >= 0, v >= 0)
    m.solve(display=False)
    return m.get(), float(x.get())


def cost(x_fixed, sig):
    m = ro.Model()
    a, v = m.dvar(), m.dvar()
    m.min(cr * x_fixed + ca * a - pv * v)
    m.st(sig * x_fixed + a - v == D, a >= 0, v >= 0)
    m.solve(display=False)
    return m.get()


def ws():
    vals = []
    for sig in sigma:
        m = ro.Model()
        x = m.dvar(); a, v = m.dvar(), m.dvar()
        m.min(cr * x + ca * a - pv * v)
        m.st(sig * x + a - v == D, x >= 0, x <= XMAX, a >= 0, v >= 0)
        m.solve(display=False)
        vals.append(m.get())
    return float(p @ np.array(vals))


def eev():
    sbar = float(p @ sigma)
    m = ro.Model()
    x = m.dvar(); a, v = m.dvar(), m.dvar()
    m.min(cr * x + ca * a - pv * v)
    m.st(sbar * x + a - v == D, x >= 0, x <= XMAX, a >= 0, v >= 0)
    m.solve(display=False)
    x_ev = float(x.get())
    return float(p @ np.array([cost(x_ev, s) for s in sigma])), x_ev


def evaluer(MWh_reserves):
    x = float(MWh_reserves)
    return {"objective": float(p @ np.array([cost(x, s) for s in sigma])),
            "feasible": bool(0 <= x <= XMAX)}

if __name__ == "__main__":
    v_rp, x_rp = rp(); v_ws = ws(); v_eev, x_ev = eev()
    print(f"RP   = {v_rp:9.2f}  x* = {x_rp:.2f}")
    print(f"EEV  = {v_eev:9.2f}  x_EV = {x_ev:.2f}")
    print(f"WS   = {v_ws:9.2f}")
    print(f"VSS  = EEV - RP = {v_eev - v_rp:8.2f}")
    print(f"EVPI = RP - WS  = {v_rp - v_ws:8.2f}")
    for k, att, obt in [("RP",16000,v_rp),("EEV",16000,v_eev),("WS",16000,v_ws),
                        ("VSS",0,v_eev-v_rp),("EVPI",0,v_rp-v_ws)]:
        print(f"{k:5s} attendu {att:9.2f}  obtenu {obt:9.2f}  {'OK' if abs(obt-att)<0.01 else 'ECART'}")

    _ecrire(__file__, id="P15", sens="min", decision={"MWh_reserves": x_rp},
            objective={"RP": v_rp, "WS": v_ws, "EEV": v_eev},
            checks=[{"name": "EVPI nul", "expected": 0.0, "obtained": v_rp - v_ws,
                     "ok": abs(v_rp - v_ws) < 0.01},
                    {"name": "VSS nul", "expected": 0.0, "obtained": v_eev - v_rp,
                     "ok": abs(v_eev - v_rp) < 0.01},
                    {"name": "reservation saturee a la borne", "expected": XMAX,
                     "obtained": x_rp, "ok": abs(x_rp - XMAX) < 1e-6}])
