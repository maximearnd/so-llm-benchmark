"""P14 -- base isolee. MINIMISATION. Reference a la main :
plan garanti 340 m3 = 120 200 EUR, plan stochastique 280 m3 = 118 520 EUR, garantie 1 680 EUR."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

CX, CM, CA, CR = 310.0, 95.0, 1200.0, 120.0   # chargement, fioul, largage, report
BESOIN = 520.0
xi = np.array([180.0, 240.0, 300.0, 340.0])
p = np.array([0.15, 0.30, 0.35, 0.20])
S = len(xi)


def rp(no_airdrop=False):
    m = ro.Model()
    x = m.dvar()
    u, mm, a = m.dvar(S), m.dvar(S), m.dvar(S)
    m.min(CX * x + (p * (CM * mm + CA * a - CR * (x - u))).sum())
    m.st(u + mm + a == BESOIN, mm <= xi, u <= x, x >= 0, u >= 0, mm >= 0, a >= 0)
    if no_airdrop:
        m.st(a <= 0)
    m.solve(display=False)
    return m.get(), float(x.get())


def cost(xf, xi_s):
    m = ro.Model()
    u, mm, a = m.dvar(), m.dvar(), m.dvar()
    m.min(CX * xf + CM * mm + CA * a - CR * (xf - u))
    m.st(u + mm + a == BESOIN, mm <= xi_s, u <= xf, u >= 0, mm >= 0, a >= 0)
    m.solve(display=False)
    return m.get()


def ws():
    vals = []
    for xi_s in xi:
        m = ro.Model()
        x = m.dvar(); u, mm, a = m.dvar(), m.dvar(), m.dvar()
        m.min(CX * x + CM * mm + CA * a - CR * (x - u))
        m.st(u + mm + a == BESOIN, mm <= xi_s, u <= x, x >= 0, u >= 0, mm >= 0, a >= 0)
        m.solve(display=False)
        vals.append(m.get())
    return float(p @ np.array(vals)), vals


def eev():
    xb = float(p @ xi)
    m = ro.Model()
    x = m.dvar(); u, mm, a = m.dvar(), m.dvar(), m.dvar()
    m.min(CX * x + CM * mm + CA * a - CR * (x - u))
    m.st(u + mm + a == BESOIN, mm <= xb, u <= x, x >= 0, u >= 0, mm >= 0, a >= 0)
    m.solve(display=False)
    xe = float(x.get()); annonce = m.get()
    return float(p @ np.array([cost(xe, s) for s in xi])), xe, annonce


def evaluer(chargement_m3):
    x = float(chargement_m3)
    return {"objective": float(p @ np.array([cost(x, s) for s in xi])),
            "feasible": x >= 0}

if __name__ == "__main__":
    v_rp, x_rp = rp(); v_g, x_g = rp(no_airdrop=True)
    v_ws, ws_each = ws(); v_eev, x_ev, annonce = eev()
    print(f"plan garanti      : x = {x_g:6.2f} m3   cout = {v_g:10.2f}")
    print(f"plan stochastique : x = {x_rp:6.2f} m3   cout = {v_rp:10.2f}")
    print(f"prix de la garantie = {v_g - v_rp:8.2f}")
    print(f"EEV  = {v_eev:10.2f}  x_EV = {x_ev:.2f}  (le modele EV annonce {annonce:.2f})")
    print(f"WS   = {v_ws:10.2f}  par scenario = {[round(a,1) for a in ws_each]}")
    print(f"VSS  = EEV - RP = {v_eev - v_rp:8.2f}")
    print(f"EVPI = RP - WS  = {v_rp - v_ws:8.2f}")
    print(f"ordre WS <= RP <= EEV : {v_ws <= v_rp + 1e-6 <= v_eev + 1e-6}")
    for k, att, obt in [("garanti",120200,v_g),("stochastique",118520,v_rp),
                        ("x garanti",340,x_g),("x stoch",280,x_rp),("garantie",1680,v_g-v_rp)]:
        print(f"{k:13s} attendu {att:10.2f}  obtenu {obt:10.2f}  {'OK' if abs(obt-att)<1 else 'ECART'}")

    _ecrire(__file__, id="P14", sens="min",
            decision={"chargement_m3": x_rp, "chargement_plan_garanti_m3": x_g},
            objective={"RP": v_rp, "WS": v_ws, "EEV": v_eev},
            checks=[{"name": "plan garanti a 340 m3", "expected": 340, "obtained": x_g,
                     "ok": abs(x_g - 340) < 1e-6},
                    {"name": "plan stochastique strictement sous le plan garanti",
                     "expected": True, "obtained": x_rp < x_g, "ok": bool(x_rp < x_g)},
                    {"name": "prix de la garantie", "expected": 1680,
                     "obtained": v_g - v_rp, "ok": abs((v_g - v_rp) - 1680) < 1}])
