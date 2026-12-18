"""P09 -- couverture electrique d'une fonderie. MINIMISATION, averse au risque.
Cout du scenario : C_s(x) = 1000 * [118 x + pi_s (18 - x)], x blocs forward entiers dans [0, 18].
Deux objectifs : esperance, puis CVaR a 95 % par Rockafellar et Uryasev."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

FORWARD, VOLUME_GWH, MWH = 118.0, 18, 1000.0
pi = np.array([71.0, 88.0, 112.0, 185.0, 340.0])
p = np.array([0.40, 0.25, 0.20, 0.10, 0.05])
NOMS = ["calme", "peu tendu", "tendu", "vague de froid", "panne + froid"]
S = len(pi)


def cout(x):
    """Vecteur des couts par scenario pour x blocs."""
    return MWH * (FORWARD * x + pi * (VOLUME_GWH - x))


def esperance():
    m = ro.Model()
    x = m.dvar(vtype='I')
    m.min(MWH * (FORWARD * x + (p * pi).sum() * (VOLUME_GWH - x)))
    m.st(x >= 0, x <= VOLUME_GWH)
    m.solve(display=False)
    return int(round(float(x.get())))


def cvar_modele(alpha=0.95):
    """Rockafellar-Uryasev : min eta + 1/(1-alpha) * sum_s p_s z_s, z_s >= C_s(x) - eta."""
    m = ro.Model()
    x = m.dvar(vtype='I')
    eta = m.dvar()
    z = m.dvar(S)
    c = MWH * (FORWARD * x + pi * (VOLUME_GWH - x))
    m.min(eta + (1 / (1 - alpha)) * (p * z).sum())
    m.st(z >= c - eta, z >= 0, x >= 0, x <= VOLUME_GWH)
    m.solve(display=False)
    return int(round(float(x.get()))), m.get(), float(eta.get())


def cvar_directe(x, alpha=0.95):
    """CVaR par lecture de la queue : moyenne ponderee des (1-alpha) pires issues."""
    c = cout(x)
    o = np.argsort(c)[::-1]
    reste, total = 1 - alpha, 0.0
    for i in o:
        pris = min(p[i], reste)
        total += pris * c[i]
        reste -= pris
        if reste <= 1e-12:
            break
    return total / (1 - alpha)


def evaluer(blocs_forward):
    x = int(round(blocs_forward))
    return {"objective": cvar_directe(x), "esperance": float(p @ cout(x)),
            "cvar95": cvar_directe(x), "feasible": bool(0 <= x <= VOLUME_GWH)}

if __name__ == "__main__":
    x_e = esperance()
    x_c, val_c, eta = cvar_modele()
    esp = lambda x: float(p @ cout(x))
    print(f"prix spot espere = {float(p @ pi):.2f} EUR/MWh, forward = {FORWARD:.2f}"
          f"  -> couvrir coute {FORWARD - float(p @ pi):.2f} EUR/MWh en moyenne\n")
    print(f"{'decision':28s} {'blocs':>6} {'cout moyen':>14} {'CVaR 95 %':>14}")
    for nom, x in [("optimum en esperance", x_e), ("optimum en CVaR 95 %", x_c)]:
        print(f"{nom:28s} {x:6d} {esp(x):14,.0f} {cvar_directe(x):14,.0f}")
    print(f"\nprix de l'assurance : {esp(x_c) - esp(x_e):,.0f} EUR de cout moyen en plus"
          f"  ({100*(esp(x_c)-esp(x_e))/esp(x_e):.1f} %)")
    print(f"benefice            : la queue a 5 % passe de {cvar_directe(x_e):,.0f}"
          f" a {cvar_directe(x_c):,.0f} EUR")

    print("\n--- controles ---")
    x0, v0, _ = cvar_modele(alpha=0.0)
    print(f"(1) alpha = 0 (aucune aversion) -> x = {x0}, soit la solution en esperance "
          f"{x_e}   {'OK' if x0 == x_e else 'ECART'}")
    ecarts = [abs(cvar_directe(x) - cout(x)[-1]) for x in range(0, 19)]
    print(f"(2) CVaR 95 % = cout du scenario a 340 EUR pour tout x : ecart max "
          f"{max(ecarts):.6f}   {'OK' if max(ecarts) < 1e-6 else 'ECART'}")
    print(f"(3) la decision CVaR couvre strictement plus : {x_c} > {x_e}   "
          f"{'OK' if x_c > x_e else 'ECART'}")
    print(f"(4) modele RU et lecture directe concordent : {val_c:,.2f} contre "
          f"{cvar_directe(x_c):,.2f}   {'OK' if abs(val_c - cvar_directe(x_c)) < 1 else 'ECART'}")
    print(f"    VaR 95 % a l'optimum : eta = {eta:,.0f} EUR")
    print("\ncout par scenario a l'optimum CVaR :")
    for nom, pr, c in zip(NOMS, p, cout(x_c)):
        print(f"   {nom:16s} p = {pr:.2f}   {c:12,.0f} EUR")

    _ecrire(__file__, id="P09", sens="min",
            decision={"blocs_forward_esperance": x_e, "blocs_forward_cvar95": x_c},
            checks=[{"name": "alpha = 0 redonne la solution en esperance", "expected": x_e,
                     "obtained": x0, "ok": x0 == x_e},
                    {"name": "CVaR 95 % = cout du scenario a 340 EUR", "expected": True,
                     "obtained": max(ecarts) < 1e-6, "ok": max(ecarts) < 1e-6},
                    {"name": "la decision CVaR couvre strictement plus", "expected": True,
                     "obtained": x_c > x_e, "ok": bool(x_c > x_e)}],
            notes=f"Cout moyen : {esp(x_e):.0f} en esperance, {esp(x_c):.0f} en CVaR. "
                  f"Queue a 5 % : {cvar_directe(x_e):.0f} contre {cvar_directe(x_c):.0f}.")
