"""P13 -- depistage de sols pollues (Dorfman). MINIMISATION, decision entiere unidimensionnelle.
Modele statique sans recours : enumeration exacte sur k.
Reference a la main : E[M(4)] = 435,5 analyses, E[M(5)] = 426,2, optimum k = 5 et non 4."""
import numpy as np
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "_tools"))
from so_results import ecrire as _ecrire

N, P_CONTAM, COUT = 1000, 0.05, 46.0


def analyses(k):
    return N / k + N * (1.0 - (1.0 - P_CONTAM) ** k)


def evaluer(taille_de_lot):
    k = int(round(taille_de_lot))
    if k < 1:
        return {"objective": float("inf"), "feasible": False}
    return {"objective": COUT * analyses(k), "analyses": analyses(k), "feasible": True}

if __name__ == "__main__":
    ks = np.arange(1, 31)
    vals = np.array([analyses(int(k)) for k in ks])
    k_star = int(ks[int(np.argmin(vals))])
    print(f"k* = {k_star}   analyses attendues = {analyses(k_star):.2f}"
          f"   cout = {COUT * analyses(k_star):.2f} EUR")
    print(f"approximation 1/sqrt(p) = {1/np.sqrt(P_CONTAM):.2f}  -> k = {round(1/np.sqrt(P_CONTAM))}")
    print(f"sans groupage (k = 1)   analyses = {analyses(1):.2f}"
          f"   cout = {COUT * analyses(1):.2f} EUR")
    print("\nvoisinage de l'optimum :")
    for k in range(2, 9):
        print(f"  k = {k}  analyses = {analyses(k):8.2f}  cout = {COUT*analyses(k):10.2f}"
              f"{'   <-- optimum' if k == k_star else ''}")
    for key, att, obt in [("k*", 5, k_star), ("E[M(4)]", 435.49, analyses(4)),
                          ("E[M(5)]", 426.22, analyses(5))]:
        print(f"{key:9s} attendu {att:9.2f}  obtenu {float(obt):9.2f}  {'OK' if abs(float(obt)-att)<0.05 else 'ECART'}")

    _ecrire(__file__, id="P13", sens="min", decision={"taille_de_lot": k_star},
            checks=[{"name": "E[M(4)] recalcule", "expected": 435.49,
                     "obtained": analyses(4), "ok": abs(analyses(4) - 435.49) < 0.05},
                    {"name": "E[M(5)] recalcule", "expected": 426.22,
                     "obtained": analyses(5), "ok": abs(analyses(5) - 426.22) < 0.05},
                    {"name": "l'optimum differe de l'approximation 1/sqrt(p)",
                     "expected": True,
                     "obtained": k_star != round(1 / np.sqrt(P_CONTAM)),
                     "ok": k_star != round(1 / np.sqrt(P_CONTAM))}],
            notes=f"Cout optimal {COUT * analyses(k_star):.2f} EUR contre "
                  f"{COUT * analyses(1):.2f} sans groupage. Modele statique non lineaire.")
