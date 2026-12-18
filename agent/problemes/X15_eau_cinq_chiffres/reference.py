"""X15 eau : cinq chiffres demandés (décision, coût espéré, probabilité de rationnement, VSS,
EVPI). Teste la complétude du JSON et les définitions (VSS = EEV - RP en minimisation).
Problème écrit par Claude (IA), hors benchmark. Unités : milliers de m3, euros."""
import json, os

DROIT, CAMION, CAMION_MAX, RATION = 400, 1300, 150, 3600     # EUR par millier de m3
S = [(200, 0.3), (350, 0.4), (500, 0.2), (700, 0.1)]
PAS = 50


def cout_scenario(q, d):
    manque = max(0, d - q)
    camion = min(CAMION_MAX, manque)
    return CAMION * camion + RATION * (manque - camion)


def cout(q, scen=S):
    return DROIT * q + sum(p * cout_scenario(q, d) for d, p in scen)


def evaluer(droits):
    return {"objective": cout(droits), "feasible": droits >= 0}


GRILLE = range(0, 1001, PAS)


def optimum():
    return min(GRILLE, key=cout)


if __name__ == "__main__":
    q = optimum(); rp = cout(q)
    p_ration = sum(p for d, p in S if d - q > CAMION_MAX)
    moy = sum(d * p for d, p in S)
    q_ev = min(GRILLE, key=lambda x: cout(x, [(moy, 1.0)]))
    eev = cout(q_ev); vss = eev - rp
    ws = sum(p * min(cout(x, [(d, 1.0)]) for x in GRILLE) for d, p in S); evpi = rp - ws
    print("q", q, "RP", rp, "P(rationnement)", p_ration, "moyenne", moy, "q_EV", q_ev, "EEV", eev, "VSS", vss, "WS", ws, "EVPI", evpi)
    json.dump({"id": "X15", "sense": "min", "objective": rp, "decision": {"droits": q},
               "valeur": {"libelle": "EVPI", "attendue": evpi, "tolerance": 0.01},
               "valeurs_secondaires": [
                   {"nom": "cout_espere", "motif": "expected.*cost|cost.*expect|^rp$|recourse_problem", "attendue": rp, "tolerance": 0.01},
                   {"nom": "p_rationnement", "motif": "prob|ration|chance|likel", "attendue": p_ration, "tolerance": 0.01},
                   {"nom": "vss", "motif": "vss|value.*stochastic|stochastic.*solution", "attendue": vss, "tolerance": 0.01}],
               "motifs": {"droits": "^(?!.*(cost|value|prob)).*(right|purchas|buy|volume)"},
               "descriptions": {"droits": "water rights bought in April (thousand m3)", "cout_espere": "expected cost of the plan", "p_rationnement": "probability of rationing under the plan", "vss": "expected saving versus the plan computed from the average deficit (VSS)"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
