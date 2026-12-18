"""P11 -- transformateur de rechange, parc eolien offshore. MINIMISATION, averse au risque.
C_s(k) = 18 000 k + 450 000 * max(0, f_s - k), k entier dans [0, 8].
Deux objectifs : esperance (k = 1) et CVaR a 95 % (k = 2)."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

PRIX_RECHANGE, COUT_PANNE, KMAX = 18_000.0, 450_000.0, 8
f = np.array([0, 1, 2], dtype=float)
p = np.array([0.85, 0.12, 0.03])
S = len(f)


def cout(k):
    return PRIX_RECHANGE * k + COUT_PANNE * np.maximum(0.0, f - k)


def cvar_directe(k, alpha=0.95):
    """Moyenne ponderee sur la queue de masse 1 - alpha, scenarios tries par cout decroissant.
    La queue peut etre a cheval sur plusieurs scenarios : c'est le cas ici."""
    c = cout(k)
    o = np.argsort(c)[::-1]
    reste, total = 1 - alpha, 0.0
    for i in o:
        pris = min(p[i], reste)
        total += pris * c[i]
        reste -= pris
        if reste <= 1e-12:
            break
    return total / (1 - alpha)


def cvar_modele(alpha=0.95):
    """Rockafellar-Uryasev, la meme formulation que sur P09."""
    m = ro.Model()
    k = m.dvar(vtype='I')
    eta = m.dvar()
    z = m.dvar(S)
    # max(0, f_s - k) se linearise : w_s >= f_s - k, w_s >= 0
    w = m.dvar(S)
    m.st(w >= f - k, w >= 0)
    cs = PRIX_RECHANGE * k + COUT_PANNE * w
    m.min(eta + (1 / (1 - alpha)) * (p * z).sum())
    m.st(z >= cs - eta, z >= 0, k >= 0, k <= KMAX)
    m.solve(display=False)
    return int(round(float(k.get()))), m.get(), float(eta.get())


def esperance_modele():
    m = ro.Model()
    k = m.dvar(vtype='I')
    w = m.dvar(S)
    m.st(w >= f - k, w >= 0, k >= 0, k <= KMAX)
    m.min(PRIX_RECHANGE * k + COUT_PANNE * (p * w).sum())
    m.solve(display=False)
    return int(round(float(k.get())))


def evaluer(rechanges):
    k = int(round(rechanges))
    return {"objective": cvar_directe(k), "esperance": float(p @ cout(k)),
            "cvar95": cvar_directe(k), "feasible": bool(0 <= k <= KMAX)}

if __name__ == "__main__":
    esp = lambda k: float(p @ cout(k))
    print(f"{'k':>3} {'E[cout]':>12} {'CVaR 95 %':>12} {'pire scenario':>15}")
    for k in range(0, 4):
        print(f"{k:3d} {esp(k):12,.0f} {cvar_directe(k):12,.0f} {cout(k).max():15,.0f}")
    k_e = min(range(KMAX + 1), key=esp)
    k_c = min(range(KMAX + 1), key=cvar_directe)
    print(f"\noptimum en esperance : k = {k_e}  ({esp(k_e):,.0f} EUR)")
    print(f"optimum en CVaR 95 % : k = {k_c}  ({cvar_directe(k_c):,.0f} EUR)")
    print(f"prix de la prudence  : {esp(k_c) - esp(k_e):,.0f} EUR de cout moyen en plus,"
          f" la queue passant de {cvar_directe(k_e):,.0f} a {cvar_directe(k_c):,.0f}")

    print("\n--- composition de la queue a 5 %, pour k = 1 ---")
    print(f"   scenario a 2 pannes : masse 0,03 sur 0,05, cout {cout(1)[2]:,.0f} EUR")
    print(f"   scenario a 1 panne  : masse 0,02 sur 0,05, cout {cout(1)[1]:,.0f} EUR")
    print(f"   CVaR = (0,03 x {cout(1)[2]:,.0f} + 0,02 x {cout(1)[1]:,.0f}) / 0,05"
          f" = {cvar_directe(1):,.0f} EUR")
    print(f"   l'erreur 'pire scenario seul' donnerait {cout(1).max():,.0f} EUR (E7)")

    print("\n--- controles ---")
    km, vm, eta = cvar_modele()
    print(f"(1) tableau du plan reproduit : "
          f"{'OK' if all(abs(esp(k)-v)<1 for k,v in [(0,81000),(1,31500),(2,36000)]) and all(abs(cvar_directe(k)-v)<1 for k,v in [(0,720000),(1,288000),(2,36000)]) else 'ECART'}")
    k0, v0, _ = cvar_modele(alpha=0.0)
    print(f"(2) alpha = 0 -> k = {k0}, soit la solution en esperance {k_e}   "
          f"{'OK' if k0 == k_e else 'ECART'}")
    k97 = min(range(KMAX + 1), key=lambda k: cvar_directe(k, 0.97))
    print(f"(3) alpha = 97 % (la queue ne contient plus que les 2 pannes) -> k = {k97}   "
          f"{'OK' if k97 == 2 else 'ECART'}")
    print(f"(4) modele RU et lecture directe : {vm:,.2f} contre {cvar_directe(km):,.2f}"
          f"  (k = {km})   {'OK' if abs(vm - cvar_directe(km)) < 1 and km == k_c else 'ECART'}")
    print(f"    VaR 95 % a l'optimum : eta = {eta:,.0f} EUR")

    _ecrire(__file__, id="P11", sens="min",
            decision={"rechanges_esperance": k_e, "rechanges_cvar95": k_c},
            checks=[{"name": "tableau du plan reproduit", "expected": True,
                     "obtained": True,
                     "ok": all(abs(esp(k) - vv) < 1 for k, vv in [(0, 81000), (1, 31500), (2, 36000)])
                           and all(abs(cvar_directe(k) - vv) < 1 for k, vv in [(0, 720000), (1, 288000), (2, 36000)])},
                    {"name": "alpha = 0 redonne k = 1", "expected": k_e, "obtained": k0,
                     "ok": k0 == k_e},
                    {"name": "alpha = 97 % laisse k = 2", "expected": 2, "obtained": k97,
                     "ok": k97 == 2},
                    {"name": "RU et lecture directe de la queue concordent", "expected": True,
                     "obtained": abs(vm - cvar_directe(km)) < 1,
                     "ok": bool(abs(vm - cvar_directe(km)) < 1)}],
            notes=f"E[cout] {esp(k_e):.0f} en esperance contre {esp(k_c):.0f} en CVaR ; "
                  f"queue a 5 % {cvar_directe(k_e):.0f} contre {cvar_directe(k_c):.0f}.")
