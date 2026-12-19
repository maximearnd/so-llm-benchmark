"""X18 location de skis : corrélation donnée en mots (les deux demandes montent et baissent
ensemble : loi jointe comonotone, 2 scénarios et non 4) ; une ressource de recours partagée
(réglages en atelier) rend la corrélation décisive. Problème écrit par Claude (IA), hors benchmark."""
import json, os

C_SKI, C_SURF, R_SKI, R_SURF, V_SKI, V_SURF, REGLAGES = 180, 220, 520, 600, 90, 100, 500
JOINTE = {(400, 150): 0.6, (250, 90): 0.4}


def saison(skis, surfs, d_ski, d_surf):
    rs = min(surfs, d_surf, REGLAGES)              # un surf rapporte plus par réglage
    rk = min(skis, d_ski, REGLAGES - rs)
    return R_SURF * rs + R_SKI * rk + V_SURF * (surfs - rs) + V_SKI * (skis - rk) - C_SKI * skis - C_SURF * surfs


def evaluer(skis, snowboards, jointe=JOINTE):
    e = sum(p * saison(skis, snowboards, a, b) for (a, b), p in jointe.items())
    return {"objective": e, "feasible": skis >= 0 and snowboards >= 0}


def optimum(jointe=JOINTE):
    return max(((s, b) for s in range(0, 501) for b in range(0, 201)), key=lambda t: evaluer(*t, jointe)["objective"])


if __name__ == "__main__":
    s, b = optimum(); v = evaluer(s, b)["objective"]
    ind = {(a, c): pa * pc for a, pa in {400: .6, 250: .4}.items() for c, pc in {150: .6, 90: .4}.items()}
    si, bi = optimum(ind)
    print("optimum", s, b, v, "| indépendance", si, bi, "regret %.2f%%" % ((v - evaluer(si, bi)["objective"]) / v * 100))
    print("voisins", [(x, evaluer(x, b)["objective"]) for x in (340, 349, 350, 351, 360)])
    json.dump({"id": "X18", "sense": "max", "objective": v, "decision": {"skis": s, "snowboards": b},
               "motifs": {"skis": "ski(?!.*board)", "snowboards": "board|surf"},
               "descriptions": {"skis": "pairs of skis bought before the season", "snowboards": "snowboards bought before the season"},
               "pieges": {"independance": [si, bi]},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
