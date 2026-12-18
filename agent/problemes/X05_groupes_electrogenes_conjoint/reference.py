"""X05 groupes électrogènes : contrainte en probabilité CONJOINTE (les deux districts en même
temps) sur une loi jointe discrète. Problème écrit par Claude (IA), hors benchmark."""
import json, os

S = [(5, 4, 0.50), (6, 5, 0.22), (4, 6, 0.12), (10, 5, 0.06), (5, 10, 0.06), (8, 8, 0.04)]
C_N, C_S, LOC, NIVEAU = 30e3, 28e3, 45e3, 0.90


def p_conjointe(n, s):
    return sum(p for a, b, p in S if a <= n and b <= s)


def evaluer(nord, sud):
    cout = C_N * nord + C_S * sud + sum(p * LOC * (max(0, a - nord) + max(0, b - sud)) for a, b, p in S)
    return {"objective": cout, "feasible": nord >= 0 and sud >= 0 and p_conjointe(nord, sud) >= NIVEAU - 1e-9}


def optimum():
    R = [(n, s) for n in range(16) for s in range(16) if evaluer(n, s)["feasible"]]
    return min(R, key=lambda t: evaluer(*t)["objective"])


if __name__ == "__main__":
    n, s = optimum(); v = evaluer(n, s)["objective"]
    print("optimum", n, s, round(v), "P conjointe", p_conjointe(n, s))
    ex = sorted((evaluer(a, b)["objective"], a, b) for a in range(16) for b in range(16) if evaluer(a, b)["feasible"])[:3]
    print("3 meilleurs", ex)
    pi = min(((a, b) for a in range(16) for b in range(16)
              if sum(p for x, y, p in S if x <= a) >= .9 and sum(p for x, y, p in S if y <= b) >= .9),
             key=lambda t: evaluer(*t)["objective"])
    print("piège contraintes individuelles", pi, round(evaluer(*pi)["objective"]), "P conjointe", p_conjointe(*pi))
    json.dump({"id": "X05", "sense": "min", "objective": v, "decision": {"nord": n, "sud": s},
               "motifs": {"nord": "nord|north", "sud": "sud|south"},
               "pieges": {"contraintes_individuelles": {"decision": list(pi), "p_conjointe": p_conjointe(*pi)}},
               "descriptions": {"nord": "generators bought for Nordbach", "sud": "generators bought for Sudrain"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
