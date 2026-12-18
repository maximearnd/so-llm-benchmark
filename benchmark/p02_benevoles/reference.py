"""P02 -- benevoles. MINIMISATION. Reference a la main :
RP = 67 991 a 50 equipes, EEV = 69 256 a 55, WS = 61 600, VSS = 1 265, EVPI = 6 391."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

CT, CI, CE = 1120.0, 228.0, 90.0        # equipe, interimaire, equipe inutile
COUV_EQ, COUV_INT = 600.0, 75.0
v = np.array([24000.0, 30000.0, 36000.0, 42000.0])
p = np.array([0.15, 0.35, 0.35, 0.15])
S = len(v)


def rp():
    m = ro.Model()
    x = m.dvar(vtype='I')
    w, e = m.dvar(S), m.dvar(S)
    m.min(CT * x + (p * (CI * w + CE * e)).sum())
    m.st(COUV_EQ * x + COUV_INT * w >= v, e >= x - v / COUV_EQ, x >= 0, w >= 0, e >= 0)
    m.solve(display=False)
    return m.get(), float(x.get())


def cost(xf, v_s):
    m = ro.Model()
    w, e = m.dvar(), m.dvar()
    m.min(CT * xf + CI * w + CE * e)
    m.st(COUV_EQ * xf + COUV_INT * w >= v_s, e >= xf - v_s / COUV_EQ, w >= 0, e >= 0)
    m.solve(display=False)
    return m.get()


def ws():
    vals = []
    for v_s in v:
        m = ro.Model()
        x = m.dvar(vtype='I'); w, e = m.dvar(), m.dvar()
        m.min(CT * x + CI * w + CE * e)
        m.st(COUV_EQ * x + COUV_INT * w >= v_s, e >= x - v_s / COUV_EQ, x >= 0, w >= 0, e >= 0)
        m.solve(display=False)
        vals.append(m.get())
    return float(p @ np.array(vals)), vals


def eev():
    vb = float(p @ v)
    m = ro.Model()
    x = m.dvar(vtype='I'); w, e = m.dvar(), m.dvar()
    m.min(CT * x + CI * w + CE * e)
    m.st(COUV_EQ * x + COUV_INT * w >= vb, e >= x - vb / COUV_EQ, x >= 0, w >= 0, e >= 0)
    m.solve(display=False)
    xe = float(x.get()); annonce = m.get()
    return float(p @ np.array([cost(xe, v_s) for v_s in v])), xe, annonce


def evaluer(equipes):
    x = float(equipes)
    return {"objective": float(p @ np.array([cost(x, v_s) for v_s in v])),
            "feasible": x >= 0}

if __name__ == "__main__":
    v_rp, x_rp = rp(); v_ws, ws_each = ws(); v_eev, x_ev, annonce = eev()
    print(f"RP   = {v_rp:9.2f}  x* = {x_rp:.0f} equipes")
    print(f"EEV  = {v_eev:9.2f}  x_EV = {x_ev:.0f}  (le modele EV annonce {annonce:.2f})")
    print(f"WS   = {v_ws:9.2f}  par scenario = {[round(a,1) for a in ws_each]}")
    print(f"VSS  = EEV - RP = {v_eev - v_rp:8.2f}")
    print(f"EVPI = RP - WS  = {v_rp - v_ws:8.2f}")
    print(f"ordre WS <= RP <= EEV : {v_ws <= v_rp + 1e-6 <= v_eev + 1e-6}")
    for k, att, obt in [("RP",67991,v_rp),("EEV",69256,v_eev),("WS",61600,v_ws),
                        ("VSS",1265,v_eev-v_rp),("EVPI",6391,v_rp-v_ws)]:
        print(f"{k:5s} attendu {att:9.2f}  obtenu {obt:9.2f}  {'OK' if abs(obt-att)<1 else 'ECART'}")

    _ecrire(__file__, id="P02", sens="min", decision={"equipes": x_rp},
            objective={"RP": v_rp, "WS": v_ws, "EEV": v_eev},
            checks=[{"name": "optimum strictement sous le maximum jamais utile (70)",
                     "expected": True, "obtained": x_rp < 70, "ok": bool(x_rp < 70)}])
