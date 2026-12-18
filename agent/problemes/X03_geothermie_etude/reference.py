"""X03 géothermie : valeur de l'information (Bayes à partir de statistiques dans les deux
sens), prix de revente qui dépend du rapport, recours (stimulation). Problème écrit par
Claude (IA) pour tester l'agent, hors benchmark."""
import itertools, json, os

P_BON = 14 / 40
P_BON_SI_FAV, P_FAV_SI_BON = 0.7, 0.8
P_FAV = P_FAV_SI_BON * P_BON / P_BON_SI_FAV                   # 0,40
P_BON_SI_DEF = (P_BON - P_FAV * P_BON_SI_FAV) / (1 - P_FAV)
FORAGE, BON, MAUVAIS, ETUDE = 400e3, 1500e3, 100e3, 95e3
STIM, P_STIM, STIM_OK = 150e3, 0.35, 450e3
VENTE = {"aucune": 120e3, "fav": 300e3, "def": 40e3}


def valeur_forage(p_bon, stimuler):
    mauvais = (P_STIM * STIM_OK + (1 - P_STIM) * MAUVAIS - STIM) if stimuler else MAUVAIS
    return p_bon * BON + (1 - p_bon) * mauvais - FORAGE


def evaluer(etude, forer_si_favorable, forer_si_defavorable, stimuler, forer_sans_etude=None):
    ok = all(v in (0, 1) for v in (etude, forer_si_favorable, forer_si_defavorable, stimuler))
    if not etude:
        if forer_sans_etude is None:   # meilleure action sans étude (lecture généreuse)
            v = max(valeur_forage(P_BON, stimuler), VENTE["aucune"])
        else:
            v = valeur_forage(P_BON, stimuler) if forer_sans_etude else VENTE["aucune"]
        return {"objective": v, "feasible": ok}
    fav = valeur_forage(P_BON_SI_FAV, stimuler) if forer_si_favorable else VENTE["fav"]
    dfv = valeur_forage(P_BON_SI_DEF, stimuler) if forer_si_defavorable else VENTE["def"]
    return {"objective": P_FAV * fav + (1 - P_FAV) * dfv - ETUDE, "feasible": ok}


def optimum():
    return max(((e, f, d, s) for e, f, d, s in itertools.product((0, 1), repeat=4)),
               key=lambda t: evaluer(*t)["objective"])


if __name__ == "__main__":
    e, f, d, s = optimum(); v = evaluer(e, f, d, s)["objective"]
    print("optimum", (e, f, d, s), round(v))
    print("sans étude", round(evaluer(0, 1, 0, 0)["objective"]), "regret", round((v - evaluer(0, 1, 0, 0)["objective"]) / v * 100, 1), "%")
    # piège : statistiques lues à l'envers (0,7 pris pour P(fav|bon), 0,8 pour P(bon|fav))
    pf = 0.7 * P_BON / 0.8; pd = (P_BON - pf * 0.8) / (1 - pf)
    vi = pf * valeur_forage(0.8, 0) + (1 - pf) * VENTE["def"] - ETUDE
    print("piège Bayes inversé : valeur perçue de l'étude", round(vi), "contre", round(valeur_forage(P_BON, 0)), "sans étude")
    json.dump({"id": "X03", "sense": "max", "objective": v,
               "decision": {"etude": e, "forer_si_favorable": f, "forer_si_defavorable": d, "stimuler": s},
               "motifs": {"etude": "^(?!.*(after|if|when|given)).*(survey|seismic|commission)",
                          "forer_si_favorable": "(?<!un)favou?rable|positive",
                          "forer_si_defavorable": "unfavou?rable|negative",
                          "stimuler": "stimul"},
               "pieges": {"bayes_inverse": "l'étude paraît ne pas valoir son coût", "stimulation_sans_probabilite": "stimuler = 1"},
               "descriptions": {"etude": "commission the seismic survey (1 yes, 0 no)", "forer_si_favorable": "drill (1) or sell (0) after a favourable report", "forer_si_defavorable": "drill (1) or sell (0) after an unfavourable report", "stimuler": "stimulate a poor well (1 yes, 0 no)"},
               "verifie_par": ["enumeration"], "auteur": "Claude (IA), déclaré"},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
