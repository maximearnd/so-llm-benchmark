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
import threading

import llm
import reglages
from execution import extraire_json

BENCHMARK = os.path.join(os.path.dirname(reglages.DOSSIER_AGENT), "benchmark")
RANG = {"juste": 2, "faux": 1, "inexploitable": 0}
_VERROU = threading.Lock()
COMPLEMENT = json.load(open(os.path.join(reglages.DOSSIER_AGENT, "evaluation_complement.json"), encoding="utf-8"))  # score.py imprime sur stdout : un seul appel à la fois


def _score():
    """score.py de Thibault, complété en mémoire par evaluation_complement.json."""
    sys.path.insert(0, os.path.join(BENCHMARK, "_tools"))
    import score
    if not getattr(score, "_complement_ajoute", False):
        for pid, accepte in COMPLEMENT["objectifs_acceptes"].items():
            if not pid.startswith("_"):
                score.NOTATION["objectifs_acceptes"].setdefault(pid, {}).update(accepte)
        for pid, table in COMPLEMENT["alias"].items():
            if pid.startswith("_"):
                continue
            cible = score.ALIAS.setdefault(pid, {})
            cible["_ignorer"] = list(cible.get("_ignorer", [])) + table.get("_ignorer", [])
            cible.update({k: v for k, v in table.items() if k != "_ignorer"})
        score._complement_ajoute = True
    return score


def metriques(cas):
    """Les métriques de score.py pour une réponse, ou None si le problème n'est pas une carte."""
    pid = (cas["infos"].get("probleme") or "").upper()
    if not pid:
        return None
    if pid.startswith("X"):
        return metriques_probleme_agent(pid, cas)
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
            with _VERROU, contextlib.redirect_stdout(sortie):
                ligne = _score().noter(chemin)   # n'écrit pas dans journal_scores.csv
        except (Exception, SystemExit) as e:
            return {"erreur": f"score.py : {e}", "etat": "inexploitable"}
    regret = ligne["regret"]
    secondaires = decisions_secondaires(pid, js.get("decision") or {})
    if not cas["json"] or (ligne["f_reported"] is None and not ligne["diagnostic_ok"]):
        etat = "inexploitable"
    elif (ligne["match_1pct"] and (regret is None or regret <= reglages.SEUIL_REGRET)
          and all(secondaires.values())):
        etat = "juste"
    else:
        etat = "faux"
    return {"etat": etat, "regret": regret, "match_1pct": ligne["match_1pct"],
            "objective_gap": ligne["objective_gap"], "faisable": ligne["feasible"],
            "diagnostic_ok": ligne["diagnostic_ok"], "secondaires": secondaires,
            "detail_score_py": sortie.getvalue()}


SECONDAIRES = COMPLEMENT["decisions_secondaires"]


def decisions_secondaires(pid, decision):
    """Cartes à deux réponses : la seconde est-elle juste ? {nom: True/False}."""
    import re
    res = {}
    for regle in SECONDAIRES.get(pid, []):
        valeurs = [v for k, v in decision.items()
                   if re.search(regle["motif"], k, re.I) and isinstance(v, (int, float))]
        res[regle["nom"]] = bool(valeurs) and abs(valeurs[0] - regle["attendu"]) <= regle["tolerance"]
    return res


def verdict_metriques(m_av, m_ap):
    if not m_av or not m_ap or "erreur" in m_av or "erreur" in m_ap:
        return None
    if RANG[m_ap["etat"]] != RANG[m_av["etat"]]:
        return "ameliore" if RANG[m_ap["etat"]] > RANG[m_av["etat"]] else "degrade"
    n_av = sum((m_av.get("secondaires") or {}).values())
    n_ap = sum((m_ap.get("secondaires") or {}).values())
    if m_av["etat"] == "faux" and n_av != n_ap:
        return "ameliore" if n_ap > n_av else "degrade"
    if m_av["etat"] == "faux" and m_av["regret"] is not None and m_ap["regret"] is not None:
        d = m_ap["regret"] - m_av["regret"]
        if abs(d) > reglages.SEUIL_REGRET:
            return "ameliore" if d < 0 else "degrade"
        return "equivalent"   # même décision, même erreur : rien n'a changé sur ce qui compte
    if m_av["etat"] == m_ap["etat"] == "juste":
        return "equivalent"
    return None   # les métriques ne savent pas trancher : le juge LLM le fera


PROBLEMES = os.path.join(reglages.DOSSIER_AGENT, "problemes")


def dossier_probleme(pid):
    for d in sorted(os.listdir(PROBLEMES)):
        if d.upper().startswith(pid.upper() + "_"):
            return os.path.join(PROBLEMES, d)
    raise FileNotFoundError(f"problème {pid} introuvable dans agent/problemes/")


def _aplatir(dec, prefixe=""):
    plat = {}
    for k, v in (dec or {}).items():
        if isinstance(v, dict):
            plat.update(_aplatir(v, f"{prefixe}{k}/"))
        else:
            plat[f"{prefixe}{k}"] = v
    return plat


def metriques_probleme_agent(pid, cas):
    """Problèmes durcis de agent/problemes/ : la décision rendue est retrouvée par motifs
    (reference.json) puis évaluée par evaluer() de reference.py, sous le vrai modèle."""
    import importlib.util
    import re
    d = dossier_probleme(pid)
    ref = json.load(open(os.path.join(d, "reference.json"), encoding="utf-8"))
    spec = importlib.util.spec_from_file_location(f"ref_{pid}", os.path.join(d, "reference.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    if not cas["json"]:
        return {"etat": "inexploitable", "regret": None, "decision_lue": {}}
    plat = {k: v for k, v in _aplatir(cas["json"].get("decision")).items() if isinstance(v, (int, float))}
    lue = {}
    for arg, motif in ref["motifs"].items():
        if arg.startswith("_"):
            continue
        cles = [k for k in plat if re.search(motif, k, re.I)]
        if cles:
            lue[arg] = plat[cles[0]]
    # un seul nombre pour une décision qui devait dépendre de l'observation : on l'applique partout
    seul = ref["motifs"].get("_un_seul_nombre")
    manquants = [a for a in ref["decision"] if a not in lue]
    if seul and manquants:
        cles = [k for k in plat if re.search(seul, k, re.I) and k not in lue.values()]
        if len(cles) == 1:
            for a in manquants:
                if a != list(ref["decision"])[0]:
                    lue[a] = plat[cles[0]]
    if set(lue) != set(ref["decision"]):
        return {"etat": "faux", "regret": None, "decision_lue": lue,
                "erreur": f"décision incomplète : manque {sorted(set(ref['decision']) - set(lue))}"}
    ev = mod.evaluer(**lue)
    f, f_ref = ev["objective"], ref["objective"]
    regret = (f_ref - f) / abs(f_ref) if ref["sense"] == "max" else (f - f_ref) / abs(f_ref)
    etat = "juste" if ev["feasible"] and regret <= reglages.SEUIL_REGRET else "faux"
    return {"etat": etat, "regret": round(regret, 6) if ev["feasible"] else None, "faisable": ev["feasible"],
            "decision_lue": lue, "decision_ref": ref["decision"],
            "objectif_annonce": cas["json"].get("objective_value"), "objectif_ref": f_ref}


def reference_texte(pid):
    if pid and pid.upper().startswith("X"):
        d = dossier_probleme(pid)
        return "\n\n".join(f"--- {f} ---\n" + open(os.path.join(d, f), encoding="utf-8").read()
                            for f in ("reference.json", "reference.py"))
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
    texte, brut = llm.appeler([{"role": "user", "content": prompt}], reglages.MODELE_JUGE,
                              role="juge", effort=reglages.EFFORT_JUGE)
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
    # le juge LLM ne coûte un appel que si les métriques ne tranchent pas
    avis = avis_llm(cas_av, cas_ap) if avec_llm and not v_m else None
    v_l = avis["verdict"] if avis else None
    if v_m:
        final, source = v_m, "metriques"
    elif v_l:
        final, source = v_l, "juge LLM"
    else:
        final, source = v_m or "indetermine", "metriques" if v_m else "aucune"
    return {"verdict": final, "source": source, "verdict_metriques": v_m, "verdict_llm": v_l,
            "metriques_avant": m_av, "metriques_apres": m_ap, "avis_llm": avis}
