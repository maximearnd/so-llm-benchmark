"""X12 centre d'appels : probabilités données en cotes (« deux fois plus probable »),
recours borné (intérimaires au plus 10), quatre décisions dont trois conditionnelles,
questions formulées en « What ». Problème écrit par Claude (IA), hors benchmark."""
import json, os

# flop deux fois plus probable que succès ; moyen aussi probable que les deux autres réunis
P = {"flop": 2 / 6, "moyen": 3 / 6, "succes": 1 / 6}
APPELS = {"flop": 20000, "moyen": 36000, "succes": 60000}
C_PERM, C_INTERIM, INTERIM_MAX, CAPACITE, PERTE = 9000, 14000, 10, 2000, 9


def cout_scenario(perm, interim, s):
    servis = min(APPELS[s], CAPACITE * (perm + interim))
    return C_INTERIM * interim + PERTE * (APPELS[s] - servis)


def evaluer(permanents, interim_flop, interim_moyen, interim_succes):
    it = {"flop": interim_flop, "moyen": interim_moyen, "succes": interim_succes}
    ok = permanents >= 0 and all(0 <= v <= INTERIM_MAX for v in it.values())
    c = C_PERM * permanents + sum(P[s] * cout_scenario(permanents, it[s], s) for s in P)
    return {"objective": c, "feasible": ok}


def optimum():
    best = None
    for k in range(0, 41):
        it = {s: min(range(INTERIM_MAX + 1), key=lambda i: cout_scenario(k, i, s)) for s in P}
        c = evaluer(k, it["flop"], it["moyen"], it["succes"])["objective"]
        if best is None or c < best[0]:
            best = (c, k, it["flop"], it["moyen"], it["succes"])
    return best


if __name__ == "__main__":
    v, k, a, b, c = optimum()
    print("optimum", k, a, b, c, round(v))
    for kk in range(8, 22):
        it = [min(range(11), key=lambda i: cout_scenario(kk, i, s)) for s in P]
        print(kk, it, round(evaluer(kk, *it)["objective"]))
    json.dump({"id": "X12", "sense": "min", "objective": v,
               "decision": {"permanents": k, "interim_flop": a, "interim_moyen": b, "interim_succes": c},
               "motifs": {"permanents": "perman|in.?house|hire_now|core",
                          "interim_flop": "(temp|agency|interim).*(flop|low|weak)|(flop|low|weak).*(temp|agency)",
                          "interim_moyen": "(temp|agency|interim).*(moderate|medium|average|mid)|(moderate|medium|average|mid).*(temp|agency)",
                          "interim_succes": "(temp|agency|interim).*(hit|success|high|strong)|(hit|success|high|strong).*(temp|agency)"},
               "descriptions": {"permanents": "permanent agents hired now", "interim_flop": "temporary agents added after a flop", "interim_moyen": "temporary agents added after a moderate launch", "interim_succes": "temporary agents added after a hit"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
