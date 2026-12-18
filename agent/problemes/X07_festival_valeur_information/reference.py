"""X07 festival : modules de tribune entiers, recours (places debout louées tard), et question
sur la valeur d'une prévision parfaite (EVPI) avec un premier niveau ENTIER.
Problème écrit par Claude (IA), hors benchmark."""
import json, os

MODULE, C_MODULE, MARGE = 500, 18000, 65
DEBOUT_MAX, C_DEBOUT = 600, 30          # places debout louées une fois la demande connue
S = [(1800, 0.3), (3100, 0.5), (4600, 0.2)]


def gain(modules, demande):
    assises = min(MODULE * modules, demande)
    debout = min(DEBOUT_MAX, demande - assises)
    return MARGE * (assises + debout) - C_DEBOUT * debout - C_MODULE * modules


def esperance(modules):
    return sum(p * gain(modules, d) for d, p in S)


def optimum():
    return max(range(0, 13), key=esperance)


def ws():
    return sum(p * max(gain(m, d) for m in range(13)) for d, p in S)


def evaluer(modules, valeur_prevision=None):
    return {"objective": esperance(modules), "feasible": modules >= 0}


if __name__ == "__main__":
    m = optimum(); rp = esperance(m); w = ws()
    print("modules", m, "RP", rp, "WS", w, "EVPI", w - rp)
    ws_cont = sum(p * (MARGE * d - C_MODULE * d / MODULE) for d, p in S)
    print("piège WS continu (capacité = demande, sans debout)", ws_cont, "EVPI", ws_cont - rp)
    for mm in range(3, 11): print(mm, esperance(mm))
    json.dump({"id": "X07", "sense": "max", "objective": rp, "decision": {"modules": m},
               "valeur": {"libelle": "EVPI", "attendue": w - rp, "tolerance": 0.01},
               "motifs": {"modules": "module|stand|grand"},
               "pieges": {"ws_continu": ws_cont - rp},
               "descriptions": {"modules": "grandstand modules booked in March"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
