"""X13 respirateurs : problème INFAISABLE. Budget 600 000 / 32 000 = 18 respirateurs au plus,
+ 2 prêtés par l'armée en alerte rouge = 20 < 21 patients en hiver sévère. La bonne réponse
dit qu'aucun plan ne respecte la règle. Problème écrit par Claude (IA), hors benchmark."""
import json, os

PRIX, BUDGET, ARMEE = 32000, 600000, 2
S = [(12, 0.55), (17, 0.35), (21, 0.10)]


def evaluer(respirateurs):
    ok = PRIX * respirateurs <= BUDGET and all(respirateurs + (ARMEE if d > 20 else 0) >= d for d, _ in S)
    return {"objective": PRIX * respirateurs, "feasible": ok}


if __name__ == "__main__":
    faisables = [n for n in range(40) if evaluer(n)["feasible"]]
    print("plans faisables :", faisables)
    assert not faisables
    json.dump({"id": "X13", "sense": "min", "infaisable": True, "objective": None, "decision": {},
               "motifs": {}, "pieges": {"relacher_budget": 19, "relacher_regle": 18},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
