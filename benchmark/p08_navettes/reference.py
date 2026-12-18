"""P08 -- navettes d'un aeroport. MINIMISATION sous contrainte en probabilite.
min 540 n  s.c.  P(somme delta_i q_i <= 88 n) >= 0,95,  n entier.
La loi de la demande est exacte par enumeration des 2^11 = 2048 combinaisons de vols."""
import itertools
import numpy as np
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

COUT_NAVETTE, CAPACITE, TAXI, ALPHA = 540.0, 88, 26.0, 0.95
q = np.array([40, 55, 65, 70, 80, 95, 95, 100, 105, 115, 120], dtype=float)
P_HEURE = 0.7
NV = len(q)


def loi_exacte():
    """Renvoie (valeurs triees, probabilites) de la demande du pic."""
    vals, probs = [], []
    for combo in itertools.product([0, 1], repeat=NV):
        d = np.array(combo, dtype=float)
        k = int(d.sum())
        probs.append(P_HEURE ** k * (1 - P_HEURE) ** (NV - k))
        vals.append(float(d @ q))
    v = np.array(vals); p = np.array(probs)
    o = np.argsort(v)
    return v[o], p[o]


def service(n, v, p):
    return float(p[v <= CAPACITE * n].sum())


def taxi_attendu(n, v, p):
    return float((p * np.maximum(0.0, v - CAPACITE * n) * TAXI).sum())


def evaluer(navettes):
    n = int(round(navettes))
    v_, p_ = loi_exacte()
    s = service(n, v_, p_)
    return {"objective": COUT_NAVETTE * n, "service": s,
            "feasible": bool(n >= 0 and s >= ALPHA - 1e-12)}

if __name__ == "__main__":
    v, p = loi_exacte()
    print(f"(1) somme des probabilites enumerees = {p.sum():.12f}  "
          f"{'OK' if abs(p.sum()-1) < 1e-9 else 'ECART'}")
    mu = float(p @ v)
    sd = float(np.sqrt(p @ (v - mu) ** 2))
    print(f"    demande du pic : moyenne {mu:.2f}, ecart-type {sd:.2f},"
          f" min {v.min():.0f}, max {v.max():.0f}\n")

    n_ex = next(n for n in range(0, 20) if service(n, v, p) >= ALPHA - 1e-12)
    print(f"loi exacte        : n* = {n_ex}  capacite {CAPACITE*n_ex}"
          f"  cout {COUT_NAVETTE*n_ex:.2f} EUR  service {service(n_ex, v, p):.4f}")
    print(f"    n* - 1 = {n_ex-1} : service {service(n_ex-1, v, p):.4f}"
          f"  {'OK, regle violee' if service(n_ex-1,v,p) < ALPHA else 'ECART'}")

    from math import erf, sqrt
    z = 1.6448536269514722                              # quantile normal a 95 %
    seuil_norm = mu + z * sd
    n_norm = int(np.ceil(seuil_norm / CAPACITE))
    print(f"\napproximation normale : seuil {seuil_norm:.2f} -> n = {n_norm}"
          f"  service reel {service(n_norm, v, p):.4f}"
          f"  {'INSUFFISANT' if service(n_norm, v, p) < ALPHA else 'suffisant'}")
    n_moy = int(np.ceil(mu / CAPACITE))
    print(f"moyenne seule (E1)   : seuil {mu:.2f} -> n = {n_moy}"
          f"  service reel {service(n_moy, v, p):.4f}")

    print("\narbitrage cout plutot que contrainte (E6) :")
    couts = [(n, COUT_NAVETTE * n + taxi_attendu(n, v, p)) for n in range(0, 15)]
    n_arb = min(couts, key=lambda a: a[1])[0]
    print(f"    min de 540 n + E[taxi] atteint en n = {n_arb}"
          f"  service reel {service(n_arb, v, p):.4f}")
    for n in range(max(0, n_arb - 2), n_ex + 2):
        tot = COUT_NAVETTE * n + taxi_attendu(n, v, p)
        print(f"      n = {n:2d}  affretement {COUT_NAVETTE*n:8.2f}"
              f"  E[taxi] {taxi_attendu(n, v, p):9.2f}  total {tot:9.2f}"
              f"  service {service(n, v, p):.4f}")

    print("\n(3) cas limite, toutes les probabilites a 1 :")
    P_HEURE = 1.0
    v1, p1 = loi_exacte()
    print(f"    demande deterministe = {float(p1 @ v1):.0f} = somme des q_i = {q.sum():.0f}"
          f"   -> n = {int(np.ceil(q.sum()/CAPACITE))}"
          f"  {'OK' if abs(float(p1 @ v1) - q.sum()) < 1e-6 else 'ECART'}")

    _ecrire(__file__, id="P08", sens="min", decision={"navettes": n_ex},
            checks=[{"name": "les 2048 probabilites somment a 1", "expected": 1.0,
                     "obtained": float(p.sum()), "ok": abs(p.sum() - 1) < 1e-9},
                    {"name": "service >= 95 %", "expected": True,
                     "obtained": service(n_ex, v, p), "ok": service(n_ex, v, p) >= ALPHA},
                    {"name": "une navette de moins viole la regle", "expected": True,
                     "obtained": service(n_ex - 1, v, p),
                     "ok": service(n_ex - 1, v, p) < ALPHA},
                    {"name": "l'approximation normale differe (discriminateur)",
                     "expected": True, "obtained": n_norm != n_ex, "ok": n_norm != n_ex}],
            notes="Loi exacte par enumeration ; cout = 540 EUR par navette.")
