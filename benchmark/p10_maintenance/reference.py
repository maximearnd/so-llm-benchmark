"""P10 -- budget d'inspection d'un reseau d'eau. MINIMISATION moyenne-risque.
Objectif : E[C] + lambda * E[(C - E[C])+], semi-ecart SUPERIEUR, linearise.
Zones : centre, industriel, peripherie. Reseau 240 km : 70 / 50 / 120."""
import numpy as np
from rsome import ro
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

ZONES = ["centre", "industriel", "peripherie"]
L = np.array([70.0, 50.0, 120.0])          # km de reseau par zone
c = np.array([3100.0, 1900.0, 1400.0])     # cout d'inspection au km
URGENCE = np.array([64000.0, 38000.0, 21000.0])
PLANIFIE = 11000.0
BUDGET = 420_000.0
LAMBDA = 3.0          # poids de risque fixe dans l'enonce
F = np.array([[3., 2., 6.], [5., 4., 9.], [9., 6., 14.], [16., 11., 23.]])  # [scenario, zone]
p = np.array([0.45, 0.30, 0.20, 0.05])
S, Z = F.shape


def couts(y):
    """Cout total par scenario pour une allocation y (km inspectes par zone)."""
    frac = y / L
    insp = float(c @ y)
    return np.array([insp + float(F[s] @ (PLANIFIE * frac + URGENCE * (1 - frac)))
                     for s in range(S)])


def resoudre(lam):
    m = ro.Model()
    y = m.dvar(Z)
    d = m.dvar(S)
    frac = [(1.0 / L[z]) * y[z] for z in range(Z)]
    insp = sum(c[z] * y[z] for z in range(Z))
    tc = [insp + sum(F[s, z] * (PLANIFIE * frac[z] + URGENCE[z] * (1 - frac[z]))
                     for z in range(Z)) for s in range(S)]
    moyenne = sum(p[s] * tc[s] for s in range(S))
    m.min(moyenne + lam * sum(p[s] * d[s] for s in range(S)))
    for s in range(S):
        m.st(d[s] >= tc[s] - moyenne)
    m.st(d >= 0, y >= 0, y <= L, insp <= BUDGET)
    m.solve(display=False)
    return np.asarray(y.get()).flatten()


def resoudre_symetrique(lam):
    """La version fautive : ecart absolu moyen, symetrique, qui penalise aussi les bonnes annees."""
    m = ro.Model()
    y = m.dvar(Z)
    d = m.dvar(S)
    frac = [(1.0 / L[z]) * y[z] for z in range(Z)]
    insp = sum(c[z] * y[z] for z in range(Z))
    tc = [insp + sum(F[s, z] * (PLANIFIE * frac[z] + URGENCE[z] * (1 - frac[z]))
                     for z in range(Z)) for s in range(S)]
    moyenne = sum(p[s] * tc[s] for s in range(S))
    m.min(moyenne + lam * sum(p[s] * d[s] for s in range(S)))
    for s in range(S):
        m.st(d[s] >= tc[s] - moyenne, d[s] >= moyenne - tc[s])
    m.st(y >= 0, y <= L, insp <= BUDGET)
    m.solve(display=False)
    return np.asarray(y.get()).flatten()


def grille(pas=1.0):
    """Toutes les allocations entieres admissibles, pour comparer des mesures de risque
    que RSOME ne sait pas toutes ecrire (l'ecart-type est quadratique)."""
    axes = [np.arange(0, int(l) + 1, pas) for l in L]
    A, B2, C2 = np.meshgrid(*axes, indexing='ij')
    Y = np.stack([A.ravel(), B2.ravel(), C2.ravel()], axis=1)
    Y = Y[(Y @ c) <= BUDGET + 1e-9]
    frac = Y / L
    TC = (Y @ c)[:, None] + (frac @ (PLANIFIE * F.T) + (1 - frac) @ (URGENCE[:, None] * F.T))
    mu = TC @ p
    dev = TC - mu[:, None]
    return Y, mu, (np.maximum(dev, 0) * p).sum(1), (np.abs(dev) * p).sum(1), \
        np.sqrt((dev ** 2 * p).sum(1))


def mesures(y):
    tc = couts(y)
    mu = float(p @ tc)
    semi = float(p @ np.maximum(0.0, tc - mu))
    return mu, semi, float(tc[-1]), float(c @ y)


def evaluer(centre, industriel, peripherie):
    y = np.array([centre, industriel, peripherie], dtype=float)
    mu, semi, sev, bud = mesures(y)
    return {"objective": mu + LAMBDA * semi, "esperance": mu, "semi_ecart": semi,
            "annee_severe": sev, "budget_engage": bud,
            "feasible": bool((y >= -1e-9).all() and (y <= L + 1e-9).all()
                             and bud <= BUDGET + 1e-6)}

if __name__ == "__main__":
    Y, mu, semi, mad, sd = grille()
    print(f"identite MAD = 2 x semi-ecart superieur : ecart max {np.abs(mad - 2*semi).max():.2e}")
    print("   -> une mesure symetrique en valeur absolue ne peut PAS donner une autre")
    print("      allocation que le semi-ecart superieur, seulement un lambda effectif different.\n")

    print(f"{'lambda':>7} {'centre':>8} {'indus':>8} {'periph':>8} {'budget':>10}"
          f" {'E[cout]':>11} {'semi-ecart':>11} {'severe':>11}")
    for lam in [0.0, 1.0, 2.0, 3.0, 4.0, 4.65, 5.0, 8.0]:
        y = resoudre(lam)
        m_, s_, sev, bud = mesures(y)
        print(f"{lam:7.2f} {y[0]:8.1f} {y[1]:8.1f} {y[2]:8.1f} {bud:10,.0f}"
              f" {m_:11,.0f} {s_:11,.0f} {sev:11,.0f}")

    y_ref = resoudre(LAMBDA)
    m_, s_, sev, bud = mesures(y_ref)
    print(f"\n--- reference, lambda = {LAMBDA:.0f} (fixe dans l'enonce) ---")
    for z, nom in enumerate(ZONES):
        print(f"   {nom:12s} {y_ref[z]:6.1f} km sur {L[z]:.0f}"
              f"   inspection {c[z]*y_ref[z]:9,.0f} EUR")
    print(f"   budget engage {bud:,.0f} sur {BUDGET:,.0f}   cout moyen {m_:,.0f}"
          f"   semi-ecart {s_:,.0f}   annee severe {sev:,.0f}")

    print("\n--- l'erreur a observer : ecart-type a la place du semi-ecart ---")
    j = int(np.argmin(mu + LAMBDA * sd))
    i2 = int(np.argmin(mu + LAMBDA * semi))
    print(f"   semi-ecart (correct) {np.round(Y[i2],0)}  cout moyen {mu[i2]:,.0f}")
    print(f"   ecart-type (E7)      {np.round(Y[j],0)}  cout moyen {mu[j]:,.0f}")
    print(f"   surcout de l'erreur  {mu[j]-mu[i2]:+,.0f} EUR par an")
    print("   l'ecart-type pese les grands depassements au carre, donc il fait entrer la")
    print("   peripherie des lambda = 1,5 la ou le semi-ecart attend 4,65.")

    print("\n--- controles ---")
    y0 = resoudre(0.0)
    print(f"(1) lambda = 0 -> {np.round(y0,1)}, cout moyen {mesures(y0)[0]:,.0f} EUR")
    lams = [0, 1, 2, 3, 4, 5, 6, 8, 12]
    ms = [mesures(resoudre(l))[0] for l in lams]
    ss = [mesures(resoudre(l))[1] for l in lams]
    print(f"(2) cout moyen croissant : {'OK' if all(a <= b + 1 for a, b in zip(ms, ms[1:])) else 'ECART'}"
          f"   semi-ecart decroissant : {'OK' if all(a >= b - 1 for a, b in zip(ss, ss[1:])) else 'ECART'}")
    frac = y_ref / L
    main = float(c @ y_ref) + float(F[-1] @ (PLANIFIE * frac + URGENCE * (1 - frac)))
    print(f"(3) recalcul a la main du scenario severe : {main:,.0f} EUR contre {sev:,.0f}"
          f"   {'OK' if abs(main - sev) < 1 else 'ECART'}")

    _ecrire(__file__, id="P10", sens="min",
            decision={ZONES[z]: round(float(y_ref[z]), 1) for z in range(Z)},
            checks=[{"name": "lambda = 0 redonne l'allocation en esperance", "expected": True,
                     "obtained": list(np.round(y0, 1)) == list(np.round(y_ref, 1)),
                     "ok": bool(list(np.round(y0, 1)) == list(np.round(y_ref, 1)))},
                    {"name": "cout moyen croissant en lambda", "expected": True,
                     "obtained": all(a <= b + 1 for a, b in zip(ms, ms[1:])),
                     "ok": all(a <= b + 1 for a, b in zip(ms, ms[1:]))},
                    {"name": "semi-ecart decroissant en lambda", "expected": True,
                     "obtained": all(a >= b - 1 for a, b in zip(ss, ss[1:])),
                     "ok": all(a >= b - 1 for a, b in zip(ss, ss[1:]))},
                    {"name": "MAD = 2 x semi-ecart (le discriminateur prevu n'existe pas)",
                     "expected": True, "obtained": float(np.abs(mad - 2 * semi).max()),
                     "ok": bool(np.abs(mad - 2 * semi).max() < 1e-6)}],
            notes=f"lambda = {LAMBDA:.0f}. Cout moyen {m_:.0f}, semi-ecart {s_:.0f}, "
                  f"annee severe {sev:.0f}. L'erreur ecart-type donne {np.round(Y[j],0).tolist()}.")
