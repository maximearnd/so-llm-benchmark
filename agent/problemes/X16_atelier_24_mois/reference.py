"""X16 atelier : 24 scénarios équiprobables donnés en tableau (historique), deux produits qui
partagent une capacité réservée, heures supplémentaires bornées. Recours = allocation
gloutonne par marge horaire (exacte ici : une seule ressource partagée).
Problème écrit par Claude (IA), hors benchmark."""
import json, os

HEURE, H_P, H_Q, MARGE_P, MARGE_Q = 40, 0.5, 0.8, 30, 45
SUP_MAX, C_SUP = 100, 70
HIST = [(612, 380), (540, 455), (700, 310), (455, 520), (580, 410), (630, 470), (390, 300), (720, 560),
        (505, 395), (660, 340), (470, 610), (598, 445), (530, 365), (690, 505), (420, 430), (610, 590),
        (575, 320), (480, 470), (745, 415), (555, 535), (640, 385), (500, 350), (685, 480), (600, 400)]


def second_niveau(heures, dp, dq):
    # marge horaire : P 60 EUR/h, Q 56,25 EUR/h -> P d'abord ; les heures sup coûtent 70 EUR/h,
    # plus que la marge horaire des deux produits : jamais rentables
    best = None
    for sup in (0,):
        h = heures + sup
        p = min(dp, h / H_P); h -= p * H_P
        q = min(dq, h / H_Q)
        v = MARGE_P * p + MARGE_Q * q - C_SUP * sup
        best = v if best is None else max(best, v)
    return best


def evaluer(heures):
    e = -HEURE * heures + sum(second_niveau(heures, a, b) for a, b in HIST) / len(HIST)
    return {"objective": e, "feasible": heures >= 0}


def optimum():
    return max(range(0, 1201), key=lambda h: evaluer(h)["objective"])


if __name__ == "__main__":
    h = optimum(); v = evaluer(h)["objective"]
    print("optimum", h, round(v, 2))
    mp = sum(a for a, _ in HIST) / 24; mq = sum(b for _, b in HIST) / 24
    hev = round(mp * H_P + mq * H_Q); print("moyennes", mp, mq, "heures du modèle moyen", hev, "regret %.2f%%" % ((v - evaluer(hev)["objective"]) / v * 100))
    print([round(evaluer(x)["objective"]) for x in range(h - 20, h + 21, 5)])
    json.dump({"id": "X16", "sense": "max", "objective": v, "decision": {"heures": h},
               "motifs": {"heures": "hour|capacit|reserv"},
               "descriptions": {"heures": "machine hours reserved"},
               "verifie_par": ["enumeration (pas d'une heure)"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
