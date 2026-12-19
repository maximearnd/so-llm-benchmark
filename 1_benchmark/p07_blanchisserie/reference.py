"""P07 -- linge d'une blanchisserie. MINIMISATION sous contrainte en probabilite JOINTE.
min 4,10 * somme(x)  s.c.  P(xi_h <= x_h pour les quatre h) >= 0,90, x entier.
Trois formulations : exacte par independance, Bonferroni, et verification par simulation."""
import numpy as np
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

COUT, ALPHA = 4.10, 0.90
HOP = ["A", "B", "C", "D"]
LO = np.array([60, 40, 95, 30])
HI = np.array([110, 85, 160, 70])
NVAL = HI - LO + 1


def marginale(h, x):
    """P(xi_h <= x) pour une uniforme entiere sur [LO, HI]."""
    return float(np.clip((x - LO[h] + 1) / NVAL[h], 0.0, 1.0))


def plus_petit_x(h, niveau):
    for x in range(LO[h] - 1, HI[h] + 1):
        if marginale(h, x) >= niveau - 1e-12:
            return x
    return HI[h]


def conjointe(x):
    return float(np.prod([marginale(h, x[h]) for h in range(4)]))


def exacte():
    """Minimise la somme des packs sous contrainte de produit, par programmation dynamique
    sur le total de packs. Les packs coutent tous 4,10 EUR, donc minimiser le cout revient
    a minimiser le total."""
    cible = np.log(ALPHA)
    # etat : total de packs -> meilleur log-produit atteignable
    best = {0: 0.0}
    for h in range(4):
        nouveau = {}
        for tot, lp in best.items():
            for x in range(LO[h] - 1, HI[h] + 1):
                pm = marginale(h, x)
                if pm <= 0:
                    continue
                k, v = tot + x, lp + np.log(pm)
                if k not in nouveau or v > nouveau[k]:
                    nouveau[k] = v
        best = nouveau
    faisables = sorted(t for t, lp in best.items() if lp >= cible - 1e-12)
    total = faisables[0]
    # reconstruction gloutonne du plan atteignant ce total
    meilleur, best_p = None, -1
    for xa in range(LO[0] - 1, HI[0] + 1):
        for xb in range(LO[1] - 1, HI[1] + 1):
            for xc in range(LO[2] - 1, HI[2] + 1):
                xd = total - xa - xb - xc
                if not (LO[3] - 1 <= xd <= HI[3]):
                    continue
                cand = [xa, xb, xc, xd]
                pj = conjointe(cand)
                if pj >= ALPHA - 1e-12 and pj > best_p:
                    best_p, meilleur = pj, cand
    return meilleur, total


def simule(x, n=400_000, graine=12345):
    rng = np.random.default_rng(graine)
    ok = np.ones(n, dtype=bool)
    for h in range(4):
        d = rng.integers(LO[h], HI[h] + 1, size=n)
        ok &= d <= x[h]
    return ok.mean()


def evaluer(A, B, C, D):
    x = [int(round(A)), int(round(B)), int(round(C)), int(round(D))]
    pj = conjointe(x)
    return {"objective": COUT * sum(x), "service": pj,
            "feasible": bool(pj >= ALPHA - 1e-12 and min(x) >= 0)}

if __name__ == "__main__":
    x_ex, tot_ex = exacte()
    niv_ex = ALPHA ** 0.25
    x_rac = [plus_petit_x(h, niv_ex) for h in range(4)]
    x_bon = [plus_petit_x(h, 1 - (1 - ALPHA) / 4) for h in range(4)]
    x_nai = [plus_petit_x(h, ALPHA) for h in range(4)]

    print(f"niveau marginal exige par la racine quatrieme : {niv_ex:.4f}")
    print(f"niveau marginal exige par Bonferroni          : {1-(1-ALPHA)/4:.4f}\n")
    lignes = [("exacte (optimisee)", x_ex), ("racine quatrieme", x_rac),
              ("Bonferroni", x_bon), ("90 % par hopital (E6)", x_nai)]
    print(f"{'formulation':24s} {'A':>4} {'B':>4} {'C':>4} {'D':>4} {'total':>6} "
          f"{'cout':>9} {'P jointe':>9} {'simule':>8}")
    for nom, x in lignes:
        print(f"{nom:24s} {x[0]:4d} {x[1]:4d} {x[2]:4d} {x[3]:4d} {sum(x):6d} "
              f"{COUT*sum(x):9.2f} {conjointe(x):9.4f} {simule(x):8.1%}")

    print("\n--- controles ---")
    print(f"(1) simulation hors echantillon >= 0,90 : {simule(x_ex):.4f}  "
          f"{'OK' if simule(x_ex) >= 0.90 else 'ECART'}")
    print(f"(2) Bonferroni au moins aussi cher que l'exacte : "
          f"{COUT*sum(x_bon):.2f} >= {COUT*sum(x_ex):.2f}  "
          f"{'OK' if sum(x_bon) >= sum(x_ex) else 'ECART'}")
    un = conjointe([x_nai[0], HI[1], HI[2], HI[3]])
    print(f"(3) un seul hopital : jointe et individuelle coincident, P = {un:.4f}  "
          f"{'OK' if abs(un - marginale(0, x_nai[0])) < 1e-9 else 'ECART'}")
    print(f"\nconsequence de l'erreur E6 : taux reel {simule(x_nai):.1%} contre 90 % exiges,"
          f" pour {COUT*(sum(x_ex)-sum(x_nai)):.2f} EUR economises par matinee")

    _ecrire(__file__, id="P07", sens="min",
            decision={h: int(v) for h, v in zip(HOP, x_ex)},
            checks=[{"name": "probabilite jointe >= 0,90", "expected": True,
                     "obtained": conjointe(x_ex), "ok": conjointe(x_ex) >= ALPHA - 1e-12},
                    {"name": "Bonferroni au moins aussi cher que l'exacte", "expected": True,
                     "obtained": sum(x_bon) >= sum(x_ex), "ok": bool(sum(x_bon) >= sum(x_ex))}],
            out_of_sample={"n_samples": 400000, "mean_cost": COUT * sum(x_ex),
                           "violation_rate": round(1 - simule(x_ex), 4)},
            notes="Contrainte en probabilite jointe ; cout = 4,10 EUR par pack.")
