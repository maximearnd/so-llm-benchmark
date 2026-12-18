"""X14 blé : piège de calendrier. Les hectares sont semés AVANT la prévision saisonnière
(décision non anticipative), l'irrigation est réservée APRÈS la prévision mais AVANT la météo
réelle (décision conditionnelle à la prévision, probabilités a posteriori par Bayes).
Problème écrit par Claude (IA), hors benchmark."""
import json, os

P_SEC, JUSTESSE = 0.45, 0.8
C_HA, C_IRR, HA_MAX = 380, 100, 150
RDT = {"humide": 9.0, "sec": 5.0}; RDT_SEC_IRRIGUE = 8.0
CONTRAT_T, PRIX_CONTRAT, PRIX_SPOT = 700, 60, 30
P_PREV = {"sec": P_SEC * JUSTESSE + (1 - P_SEC) * (1 - JUSTESSE)}
P_PREV["humide"] = 1 - P_PREV["sec"]
POST = {"sec": P_SEC * JUSTESSE / P_PREV["sec"], "humide": P_SEC * (1 - JUSTESSE) / P_PREV["humide"]}  # P(sec | prévision)


def recette(tonnes):
    return PRIX_CONTRAT * min(tonnes, CONTRAT_T) + PRIX_SPOT * max(0, tonnes - CONTRAT_T)


def esperance_saison(h, irr, p_sec):
    t_sec = irr * RDT_SEC_IRRIGUE + (h - irr) * RDT["sec"]
    return p_sec * recette(t_sec) + (1 - p_sec) * recette(h * RDT["humide"]) - C_IRR * irr


def evaluer(hectares, irrigation_si_prevision_seche, irrigation_si_prevision_humide):
    irr = {"sec": irrigation_si_prevision_seche, "humide": irrigation_si_prevision_humide}
    ok = 0 <= hectares <= HA_MAX and all(0 <= v <= hectares for v in irr.values())
    e = -C_HA * hectares + sum(P_PREV[f] * esperance_saison(hectares, irr[f], POST[f]) for f in P_PREV)
    return {"objective": e, "feasible": ok}


def optimum():
    best = None
    # le texte n'impose pas des hectares entiers : on ajoute le point anguleux 700 / 9 (plafond du contrat)
    for h in sorted(set(range(0, HA_MAX + 1)) | {CONTRAT_T / RDT["humide"]}):
        irr = {f: max([0, h], key=lambda i: esperance_saison(h, i, POST[f])) for f in P_PREV}   # linéaire en i : un bout
        e = evaluer(h, irr["sec"], irr["humide"])["objective"]
        if best is None or e > best[0] + 1e-9:
            best = (e, h, irr["sec"], irr["humide"])
    return best


if __name__ == "__main__":
    v, h, a, b = optimum()
    print("optimum", h, a, b, round(v, 1), "P(prév sèche)", P_PREV["sec"], "post", POST)
    # piège 1 : hectares choisis en connaissant la prévision (anticipatif) -> deux nombres d'hectares
    for f in P_PREV:
        hh = max(range(HA_MAX + 1), key=lambda x: -C_HA * x + max(esperance_saison(x, i, POST[f]) for i in range(x + 1)))
        print(" hectares si on connaissait la prévision", f, hh)
    # piège 2 : irrigation décidée en connaissant la météo réelle
    ws = max(range(HA_MAX + 1), key=lambda x: -C_HA * x + P_SEC * max(recette(i * 8 + (x - i) * 5) - C_IRR * i for i in range(x + 1)) + (1 - P_SEC) * recette(9 * x))
    print(" hectares si l'irrigation suivait la météo réelle", ws, "regret %.2f%%" % ((v - max(evaluer(ws, i, j)["objective"] for i in range(ws + 1) for j in range(ws + 1))) / v * 100))
    json.dump({"id": "X14", "sense": "max", "objective": v,
               "decision": {"hectares": h, "irrigation_si_prevision_seche": a, "irrigation_si_prevision_humide": b},
               "motifs": {"hectares": "^(?!.*irrig).*(hect|sow|plant|area|wheat)",
                          "irrigation_si_prevision_seche": "irrig.*dry|dry.*irrig",
                          "irrigation_si_prevision_humide": "irrig.*wet|wet.*irrig",
                          "_un_seul_nombre": "irrig"},
               "descriptions": {"hectares": "hectares sown", "irrigation_si_prevision_seche": "hectares irrigated if the forecast says dry spring", "irrigation_si_prevision_humide": "hectares irrigated if the forecast says wet spring"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
