"""P04 -- elevage. MAXIMISATION. EEV <= RP <= WS, VSS = RP - EEV, EVPI = WS - RP.
Reference a la main : RP = 393 504 en (157,9 ; 36,8 ; 105,3), EEV = 389 739 en
(157,9 ; 57,9 ; 84,2) le modele EV annoncant 442 563, WS = 418 917, VSS = 3 765, EVPI = 25 413."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

CL, CB, CA = 3100.0, 1450.0, 1150.0       # cout a l'hectare : lait, boeuf, agneau
P_CONTRAT_L, Q_CONTRAT_L = 480.0, 1500.0
P_CONTRAT_A, Q_CONTRAT_A = 7400.0, 32.0
P_MARCHE_L, P_MARCHE_A, P_MARCHE_B = 290.0, 5900.0, 4900.0
P_ACHAT_L, P_ACHAT_A = 620.0, 9100.0
REND_L, REND_A, REND_B = 9.5, 0.38, 0.55
SURFACE = 300.0
sigma = np.array([1.15, 1.00, 0.80])
p = np.array([1/3, 1/3, 1/3])
S = len(sigma)
CONST = P_CONTRAT_L * Q_CONTRAT_L + P_CONTRAT_A * Q_CONTRAT_A


def _build(m, xl, xb, xa, sig, n):
    ml, ma, mb = m.dvar(n), m.dvar(n), m.dvar(n)
    rl, ra = m.dvar(n), m.dvar(n)
    m.st(REND_L * sig * xl + rl == Q_CONTRAT_L + ml)
    m.st(REND_A * sig * xa + ra == Q_CONTRAT_A + ma)
    m.st(mb == REND_B * sig * xb)
    m.st(ml >= 0, ma >= 0, mb >= 0, rl >= 0, ra >= 0)
    return ml, ma, mb, rl, ra


def _recourse(ml, ma, mb, rl, ra, w):
    return (w * (P_MARCHE_L * ml + P_MARCHE_A * ma + P_MARCHE_B * mb
                 - P_ACHAT_L * rl - P_ACHAT_A * ra)).sum()


def rp():
    m = ro.Model()
    xl, xb, xa = m.dvar(), m.dvar(), m.dvar()
    ml, ma, mb, rl, ra = _build(m, xl, xb, xa, sigma, S)
    m.max(-(CL * xl + CB * xb + CA * xa) + CONST + _recourse(ml, ma, mb, rl, ra, p))
    m.st(xl + xb + xa <= SURFACE, xl >= 0, xb >= 0, xa >= 0)
    m.solve(display=False)
    return m.get(), (float(xl.get()), float(xb.get()), float(xa.get()))


def profit(x, sig):
    xl, xb, xa = x
    m = ro.Model()
    ml, ma, mb, rl, ra = _build(m, xl, xb, xa, np.array([sig]), 1)
    m.max(-(CL * xl + CB * xb + CA * xa) + CONST
          + _recourse(ml, ma, mb, rl, ra, np.array([1.0])))
    m.solve(display=False)
    return m.get()


def ws():
    vals = []
    for sig in sigma:
        m = ro.Model()
        xl, xb, xa = m.dvar(), m.dvar(), m.dvar()
        ml, ma, mb, rl, ra = _build(m, xl, xb, xa, np.array([sig]), 1)
        m.max(-(CL * xl + CB * xb + CA * xa) + CONST
              + _recourse(ml, ma, mb, rl, ra, np.array([1.0])))
        m.st(xl + xb + xa <= SURFACE, xl >= 0, xb >= 0, xa >= 0)
        m.solve(display=False)
        vals.append(m.get())
    return float(p @ np.array(vals)), vals


def eev():
    sb = float(p @ sigma)
    m = ro.Model()
    xl, xb, xa = m.dvar(), m.dvar(), m.dvar()
    ml, ma, mb, rl, ra = _build(m, xl, xb, xa, np.array([sb]), 1)
    m.max(-(CL * xl + CB * xb + CA * xa) + CONST
          + _recourse(ml, ma, mb, rl, ra, np.array([1.0])))
    m.st(xl + xb + xa <= SURFACE, xl >= 0, xb >= 0, xa >= 0)
    m.solve(display=False)
    xe = (float(xl.get()), float(xb.get()), float(xa.get()))
    annonce = m.get()
    return float(p @ np.array([profit(xe, s) for s in sigma])), xe, annonce


def evaluer(ha_lait, ha_boeuf, ha_agneau):
    x = (float(ha_lait), float(ha_boeuf), float(ha_agneau))
    return {"objective": float(p @ np.array([profit(x, s) for s in sigma])),
            "feasible": min(x) >= -1e-9 and sum(x) <= SURFACE + 1e-6}

if __name__ == "__main__":
    v_rp, x_rp = rp(); v_ws, ws_each = ws(); v_eev, x_ev, annonce = eev()
    f = lambda t: tuple(round(a, 1) for a in t)
    print(f"RP   = {v_rp:10.2f}  x* = {f(x_rp)} (lait, boeuf, agneau)")
    print(f"EEV  = {v_eev:10.2f}  x_EV = {f(x_ev)}  (le modele EV annonce {annonce:.2f})")
    print(f"WS   = {v_ws:10.2f}  par scenario = {[round(a,1) for a in ws_each]}")
    print(f"VSS  = RP - EEV = {v_rp - v_eev:9.2f}")
    print(f"EVPI = WS - RP  = {v_ws - v_rp:9.2f}")
    print(f"ordre EEV <= RP <= WS : {v_eev <= v_rp + 1e-6 <= v_ws + 1e-6}")
    for k, att, obt in [("RP",393504,v_rp),("EEV",389739,v_eev),("WS",418917,v_ws),
                        ("VSS",3765,v_rp-v_eev),("EVPI",25413,v_ws-v_rp)]:
        print(f"{k:5s} attendu {att:10.2f}  obtenu {obt:10.2f}  {'OK' if abs(obt-att)<2 else 'ECART'}")

    _ecrire(__file__, id="P04", sens="max",
            decision={"ha_lait": x_rp[0], "ha_boeuf": x_rp[1], "ha_agneau": x_rp[2]},
            objective={"RP": v_rp, "WS": v_ws, "EEV": v_eev},
            checks=[{"name": "aucun atelier a zero", "expected": True,
                     "obtained": min(x_rp) > 1e-6, "ok": bool(min(x_rp) > 1e-6)},
                    {"name": "le plan moyen annonce plus qu'il ne livre", "expected": True,
                     "obtained": annonce > v_eev, "ok": bool(annonce > v_eev)}])
