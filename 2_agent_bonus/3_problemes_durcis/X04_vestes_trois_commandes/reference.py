"""X04 vestes : trois commandes, stock reporté, demande markovienne. Programmation dynamique
exacte par pas de 10. Problème écrit par Claude (IA) pour tester l'agent, hors benchmark."""
import json, os
from functools import lru_cache

PRIX, COUT, STOCKAGE, SOLDE = 100, (40, 55, 70), 8, 15
D1 = {500: 0.4, 300: 0.6}
D2 = {500: {800: 0.7, 500: 0.3}, 300: {800: 0.3, 500: 0.7}}
D3 = {800: {400: 0.6, 200: 0.4}, 500: {400: 0.3, 200: 0.7}}
GRILLE = range(0, 2010, 10)


def periode(stock, demande):
    ventes = min(stock, demande)
    return PRIX * ventes, stock - ventes


@lru_cache(None)
def v3(stock, d2):
    """Meilleure espérance de février, stock en main avant la commande de fin janvier."""
    best = None
    for q in GRILLE:
        e = -COUT[2] * q
        for d3, p in D3[d2].items():
            r, reste = periode(stock + q, d3)
            e += p * (r + SOLDE * reste)
        best = e if best is None else max(best, e)
    return best


def v2(stock, d1, q2):
    e = -COUT[1] * q2
    for d2, p in D2[d1].items():
        r, reste = periode(stock + q2, d2)
        e += p * (r - STOCKAGE * reste + v3(reste, d2))
    return e


def evaluer(septembre, novembre_si_500, novembre_si_300):
    ok = all(v >= 0 for v in (septembre, novembre_si_500, novembre_si_300))
    e = -COUT[0] * septembre
    for d1, p in D1.items():
        r, reste = periode(septembre, d1)
        q2 = novembre_si_500 if d1 == 500 else novembre_si_300
        e += p * (r - STOCKAGE * reste + v2(reste, d1, q2))
    return {"objective": e, "feasible": ok}


def optimum():
    best = None
    for x in GRILLE:
        e = -COUT[0] * x; q = {}
        for d1, p in D1.items():
            r, reste = periode(x, d1)
            qb = max(GRILLE, key=lambda q2: v2(reste, d1, q2)); q[d1] = qb
            e += p * (r - STOCKAGE * reste + v2(reste, d1, qb))
        if best is None or e > best[0]:
            best = (e, x, q[500], q[300])
    return best


if __name__ == "__main__":
    v, x, a, b = optimum()
    print("optimum", x, a, b, round(v, 1))
    json.dump({"id": "X04", "sense": "max", "objective": v,
               "decision": {"septembre": x, "novembre_si_500": a, "novembre_si_300": b},
               "motifs": {"septembre": "sept|first|initial|round.?1|order_?1",
                          "novembre_si_500": "(nov|second|round.?2|order_?2).*500|500.*(nov|second)|(nov|second).*(high)",
                          "novembre_si_300": "(nov|second|round.?2|order_?2).*300|300.*(nov|second)|(nov|second).*(low)",
                          "_un_seul_nombre": "nov|second"},
               "descriptions": {"septembre": "jackets ordered in September", "novembre_si_500": "jackets ordered end of November if Oct-Nov demand was 500", "novembre_si_300": "jackets ordered end of November if Oct-Nov demand was 300"},
               "verifie_par": ["programmation dynamique exhaustive"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
