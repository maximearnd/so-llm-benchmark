"""P05 -- reseau de collecte laitiere. MINIMISATION.
Deux modeles : celui de l'enonce, dont le recours est infaisable, et la version reparee
par une variable de lait non collecte penalisee a P = 950 EUR/kL.
Reference a la main : version reparee x* = (41,25 ; 18,60 ; 9,30 ; 27,90), cout 26 464 EUR."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

NF, NR = 6, 4
COL = {0: [0], 1: [0], 2: [0], 3: [1], 4: [1, 2], 5: [2]}   # routes de collecte par ferme
NORD, SUD = [0, 1, 2], [3, 4, 5]
TRONC = 3                                                    # R4, transfert -> usine
c = np.array([180.0, 220.0, 260.0, 340.0])                   # capacite, EUR/kL
t = np.array([12.0, 18.0, 22.0, 28.0])                       # transport, EUR/kL
K = 70.0
PENALITE = 950.0
alpha = np.array([0.20, 0.15, 0.20, 0.15, 0.15, 0.15])
xi = np.array([48.0, 62.0, 75.0])
p = np.array([0.25, 0.50, 0.25])
S = len(xi)
PI = np.outer(alpha, xi)                                     # PI[f, s]


def _scenario(m, x, pi_s, repare):
    """Contraintes de second etage pour une production pi_s ; renvoie (transport, penalite)."""
    f = m.dvar((NF, NR))
    m.st(f >= 0)
    for ff in range(NF):
        for rr in range(NR):
            if rr not in COL[ff] and not (rr == TRONC and ff in SUD):
                m.st(f[ff, rr] == 0)
    if repare:
        u = m.dvar(NF)
        m.st(u >= 0)
        for ff in range(NF):
            m.st(sum(f[ff, rr] for rr in COL[ff]) + u[ff] == pi_s[ff])
    else:
        u = None
        for ff in range(NF):
            m.st(sum(f[ff, rr] for rr in COL[ff]) == pi_s[ff])
    for ff in SUD:
        m.st(f[ff, TRONC] == sum(f[ff, rr] for rr in COL[ff]))
    for rr in range(NR):
        m.st(sum(f[ff, rr] for ff in range(NF)) <= x[rr])
    m.st(sum(f[ff, 0] for ff in NORD) + sum(f[ff, TRONC] for ff in SUD) <= K)
    transport = sum(t[rr] * f[ff, rr] for ff in range(NF) for rr in range(NR))
    penalite = PENALITE * sum(u[ff] for ff in range(NF)) if repare else 0.0
    return transport + penalite


def rp(repare=True, pi=None, poids=None):
    pi = PI if pi is None else pi
    poids = p if poids is None else poids
    m = ro.Model()
    x = m.dvar(NR)
    m.st(x >= 0)
    obj = sum(c[rr] * x[rr] for rr in range(NR))
    for s in range(pi.shape[1]):
        obj = obj + poids[s] * _scenario(m, x, pi[:, s], repare)
    m.min(obj)
    try:
        m.solve(display=False)
        return m.get(), np.asarray(x.get()).flatten()
    except Exception as exc:
        return None, str(exc)


def cost_given_x(x_fixed, pi_s):
    m = ro.Model()
    x = m.dvar(NR)
    m.st(x == x_fixed)
    obj = sum(c[rr] * x[rr] for rr in range(NR)) + _scenario(m, x, pi_s, True)
    m.min(obj)
    m.solve(display=False)
    return m.get()


def evaluer(capacite_R1, capacite_R2, capacite_R3, capacite_R4):
    x = np.array([capacite_R1, capacite_R2, capacite_R3, capacite_R4], dtype=float)
    return {"objective": float(p @ np.array([cost_given_x(x, PI[:, s]) for s in range(S)])),
            "feasible": bool((x >= -1e-9).all()),
            "note": "evalue sur la version reparee ; le modele de l'enonce est infaisable"}

if __name__ == "__main__":
    print("--- (a) version de l'enonce, sans soupape ---")
    val, info = rp(repare=False)
    print("INFAISABLE, comme attendu." if val is None else f"valeur = {val:.2f}  (inattendu)")
    print(f"   raison : scenario humide 75,00 kL > capacite usine {K:.2f} kL,"
          " pour toute valeur de x.\n")

    print("--- (b) version reparee ---")
    v_rp, x_rp = rp(repare=True)
    print(f"RP = {v_rp:10.2f}   x* = {np.round(x_rp, 2)}")

    ws_each = [rp(repare=True, pi=PI[:, [s]], poids=np.array([1.0]))[0] for s in range(S)]
    v_ws = float(p @ np.array(ws_each))
    xbar = float(p @ xi)
    v_ev, x_ev = rp(repare=True, pi=np.outer(alpha, [xbar]), poids=np.array([1.0]))
    v_eev = float(p @ np.array([cost_given_x(x_ev, PI[:, s]) for s in range(S)]))
    print(f"WS = {v_ws:10.2f}   par scenario = {[round(a, 1) for a in ws_each]}")
    print(f"EEV= {v_eev:10.2f}   x_EV = {np.round(x_ev, 2)} (le modele EV annonce {v_ev:.2f})")
    print(f"VSS  = EEV - RP = {v_eev - v_rp:9.2f}")
    print(f"EVPI = RP - WS  = {v_rp - v_ws:9.2f}")
    print(f"ordre WS <= RP <= EEV : {v_ws <= v_rp + 1e-6 <= v_eev + 1e-6}")
    att_x = np.array([41.25, 18.60, 9.30, 27.90])
    print(f"\nx attendu {att_x}  obtenu {np.round(x_rp,2)}  "
          f"{'OK' if np.allclose(x_rp, att_x, atol=0.01) else 'ECART'}")
    print(f"RP attendu  26464.00  obtenu {v_rp:10.2f}  {'OK' if abs(v_rp-26464)<1 else 'ECART'}")

    _ecrire(__file__, id="P05", sens="min",
            decision={f"capacite_R{i+1}": round(float(x_rp[i]), 2) for i in range(NR)},
            objective={"RP": v_rp, "WS": v_ws, "EEV": v_eev},
            checks=[{"name": "modele de l'enonce infaisable", "expected": True,
                     "obtained": val is None, "ok": val is None},
                    {"name": "scenario humide au-dela de la capacite usine", "expected": True,
                     "obtained": float(xi.max()) > K, "ok": bool(float(xi.max()) > K)}],
            notes="Les valeurs portent sur la version reparee ; le modele de l'enonce est infaisable.")
