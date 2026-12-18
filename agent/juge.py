"""Jugement automatique : la réponse « après » est-elle meilleure que la réponse « avant » ?

Deux avis, côté évaluation (le juge a le droit de lire la référence, l'agent jamais) :
  1. les métriques du protocole, calculées par benchmark/_tools/score.py (regret, match à 1 %),
     quand le problème est une carte de la banque ;
  2. un LLM juge, avec les instructions de instructions/juge.md.
Les métriques tranchent quand elles le peuvent ; sinon c'est l'avis du LLM qui compte.
"""
import contextlib
import io
import json
import os
import sys
import tempfile

import llm
import reglages
from execution import extraire_json

BENCHMARK = os.path.join(os.path.dirname(reglages.DOSSIER_AGENT), "benchmark")
RANG = {"juste": 2, "faux": 1, "inexploitable": 0}


def _score():
    sys.path.insert(0, os.path.join(BENCHMARK, "_tools"))
    import score
    return score


def metriques(cas):
    """Les métriques de score.py pour une réponse, ou None si le problème n'est pas une carte."""
    pid = (cas["infos"].get("probleme") or "").upper()
    if not pid:
        return None
    js = cas["json"] or {}
    fiche = {"problem": pid, "llm": cas["infos"].get("modele", ""),
             "strategy": cas["infos"].get("strategie", ""), "run": cas["infos"].get("tour", 1),
             "executes": bool(cas["execution"] and cas["execution"]["tourne"]),
             "reported_objective": js.get("objective_value"), "decision": js.get("decision") or {},
             "_sense_dit": js.get("sense"), "_classe_dite": js.get("model_class"),
             "_hypotheses": js.get("assumptions")}
    with tempfile.TemporaryDirectory() as d:
        chemin = os.path.join(d, "fiche.json")
        json.dump(fiche, open(chemin, "w", encoding="utf-8"))
        sortie = io.StringIO()
        try:
            with contextlib.redirect_stdout(sortie):
                ligne = _score().noter(chemin)   # n'écrit pas dans journal_scores.csv
        except (Exception, SystemExit) as e:
            return {"erreur": f"score.py : {e}", "etat": "inexploitable"}
    regret = ligne["regret"]
    if not cas["json"] or (ligne["f_reported"] is None and not ligne["diagnostic_ok"]):
        etat = "inexploitable"
    elif ligne["match_1pct"] and (regret is None or regret <= reglages.SEUIL_REGRET):
        etat = "juste"
    else:
        etat = "faux"
    return {"etat": etat, "regret": regret, "match_1pct": ligne["match_1pct"],
            "objective_gap": ligne["objective_gap"], "faisable": ligne["feasible"],
            "diagnostic_ok": ligne["diagnostic_ok"], "detail_score_py": sortie.getvalue()}


def verdict_metriques(m_av, m_ap):
    if not m_av or not m_ap or "erreur" in m_av or "erreur" in m_ap:
        return None
    if RANG[m_ap["etat"]] != RANG[m_av["etat"]]:
        return "ameliore" if RANG[m_ap["etat"]] > RANG[m_av["etat"]] else "degrade"
    if m_av["etat"] == "faux" and m_av["regret"] is not None and m_ap["regret"] is not None:
        d = m_ap["regret"] - m_av["regret"]
        if abs(d) > reglages.SEUIL_REGRET:
            return "ameliore" if d < 0 else "degrade"
    return "equivalent"


def reference_texte(pid):
    if not pid:
        return "(pas de référence : problème hors banque)"
    dossiers = [d for d in os.listdir(BENCHMARK) if d.lower().startswith(pid.lower())]
    if not dossiers:
        return "(pas de référence : problème hors banque)"
    d = os.path.join(BENCHMARK, dossiers[0])
    morceaux = []
    for f in ("reference.tex", "results.json"):
        if os.path.exists(os.path.join(d, f)):
            morceaux.append(f"--- {f} ---\n" + open(os.path.join(d, f), encoding="utf-8").read())
    return "\n\n".join(morceaux)


def avis_llm(cas_av, cas_ap):
    gabarit = open(reglages.INSTRUCTIONS_JUGE, encoding="utf-8").read()
    prompt = gabarit.format(enonce=cas_av["prompt"],
                            reference=reference_texte(cas_av["infos"].get("probleme")),
                            reponse_avant=cas_av["reponse"], reponse_apres=cas_ap["reponse"])
    texte, brut = llm.appeler([{"role": "user", "content": prompt}], reglages.MODELE_JUGE)
    js, err = extraire_json(texte)
    verdict = (js or {}).get("verdict")
    if verdict not in ("ameliore", "degrade", "equivalent"):
        verdict = None
    return {"verdict": verdict, "justification": (js or {}).get("justification", err),
            "texte": texte, "modele": brut.get("model", reglages.MODELE_JUGE)}


def juger(cas_av, cas_ap, avec_llm=None):
    avec_llm = reglages.UTILISER_JUGE_LLM if avec_llm is None else avec_llm
    m_av, m_ap = metriques(cas_av), metriques(cas_ap)
    v_m = verdict_metriques(m_av, m_ap)
    avis = avis_llm(cas_av, cas_ap) if avec_llm else None
    v_l = avis["verdict"] if avis else None
    if v_m in ("ameliore", "degrade"):
        final, source = v_m, "metriques"
    elif v_l:
        final, source = v_l, "juge LLM"
    else:
        final, source = v_m or "indetermine", "metriques" if v_m else "aucune"
    return {"verdict": final, "source": source, "verdict_metriques": v_m, "verdict_llm": v_l,
            "metriques_avant": m_av, "metriques_apres": m_ap, "avis_llm": avis}
