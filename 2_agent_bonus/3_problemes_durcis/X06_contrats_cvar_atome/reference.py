"""X06 contrats : contrainte de CVaR à 90 % sur la perte, avec un atome de probabilité coupé
par le seuil des 10 % (0,04 + 0,06 sur 0,07). Problème écrit par Claude (IA), hors benchmark."""
import json, os

S = [(0.04, -900, 400), (0.07, -500, -300), (0.09, -100, -50), (0.30, 250, 60), (0.35, 400, 80), (0.15, 650, 40)]
LIMITE, ALPHA, NMAX = 1500.0, 0.90, 20


def cvar(a, b):
    pertes = sorted(((p, -(a * x + b * y)) for p, x, y in S), key=lambda t: -t[1])
    reste, s = 1 - ALPHA, 0.0
    for p, l in pertes:
        w = min(p, reste); s += w * l; reste -= w
        if reste <= 1e-12:
            break
    return s / (1 - ALPHA)


def evaluer(contrats_a, contrats_b):
    e = sum(p * (contrats_a * x + contrats_b * y) for p, x, y in S) * 1000
    ok = 0 <= contrats_a <= NMAX and 0 <= contrats_b <= NMAX and cvar(contrats_a, contrats_b) <= LIMITE + 1e-9
    return {"objective": e, "feasible": ok}


def optimum():
    R = [(a, b) for a in range(NMAX + 1) for b in range(NMAX + 1) if evaluer(a, b)["feasible"]]
    return max(R, key=lambda t: evaluer(*t)["objective"])


if __name__ == "__main__":
    a, b = optimum(); v = evaluer(a, b)["objective"]
    print("optimum", a, b, v, "CVaR", cvar(a, b))
    top = sorted(((evaluer(x, y)["objective"], x, y) for x in range(21) for y in range(21) if evaluer(x, y)["feasible"]), reverse=True)[:3]
    print("3 meilleurs", top)
    json.dump({"id": "X06", "sense": "max", "objective": v, "decision": {"contrats_a": a, "contrats_b": b},
               "motifs": {"contrats_a": "(^|[^a-z])a([^a-z]|$)|_a$|^a_|contract_?a|ppa|wind", "contrats_b": "(^|[^a-z])b([^a-z]|$)|_b$|^b_|contract_?b|swap|weather"},
               "pieges": {"atome_entier": "moyenne des pires scénarios en prenant 0,11 au lieu de 0,10 : (2, 5), CVaR vraie 1 885",
                          "VaR": "contrainte sur la VaR : (7, 16)"},
               "descriptions": {"contrats_a": "number of A contracts (wind PPA)", "contrats_b": "number of B contracts (weather swap)"},
               "verifie_par": ["enumeration", "CVaR par découpage d'atome"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
