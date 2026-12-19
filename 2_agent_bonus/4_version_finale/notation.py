"""Notation après coup : le SEUL module qui lit les références. La boucle ne l'importe jamais.

Deux cas :
  - carte de notre banque (1_benchmark/pNN_*) : score.py de Thibault, métriques officielles du
    protocole, complété en mémoire par complements_notation.json ;
  - toute autre carte (banque d'un autre groupe, problème inédit) : reference.py (evaluer) et
    results.json (gabarit du brief) ou reference.json (nos problèmes durcis de 2_agent_bonus/3_problemes_durcis).

Les LLM nomment leurs décisions comme ils veulent. Quand ni le nom exact ni les alias ne
suffisent, un appel LLM associe les décisions attendues (noms et descriptions, jamais les
valeurs de référence) aux clés de la réponse ; le résultat est mis en cache.
"""
import contextlib
import importlib.util
import inspect
import io
import json
import os
import re
import sys
import tempfile
import threading

import config
import llm

_VERROU = threading.Lock()
RANG = {"juste": 2, "faux": 1, "inexploitable": 0}
COMPLEMENTS = json.load(open(config.COMPLEMENTS_NOTATION, encoding="utf-8"))


# --- Correspondance des noms de décision ------------------------------------------------------

def correspondance(pid, attendus, cles):
    """{nom attendu: clé de la réponse ou None}, par un appel LLM mis en cache."""
    if not attendus or not cles:
        return {}
    k = f"{pid}|{'|'.join(sorted(attendus))}||{'|'.join(sorted(cles))}"
    with _VERROU:
        cache = json.load(open(config.CACHE_CORRESPONDANCES, encoding="utf-8")) if os.path.exists(config.CACHE_CORRESPONDANCES) else {}
    if k in cache:
        return cache[k]
    demande = ("Match each requested figure to the key of the answer that gives it. Use null when no key "
               "gives that figure. Answer with a JSON object only, mapping each requested name to a key or "
               "null.\n\nRequested figures:\n" + "\n".join(f"- {n}: {d}" for n, d in attendus.items())
               + "\n\nKeys of the answer:\n" + "\n".join(f"- {c}" for c in cles))
    texte, _ = llm.appeler([{"role": "user", "content": demande}], config.MODELE_NOTATION,
                           role="notation", effort=config.EFFORT_NOTATION)
    try:
        brut = json.loads(re.search(r"\{.*\}", texte, re.S).group(0))
        res = {n: (c if c in cles else None) for n, c in brut.items() if n in attendus}
    except (AttributeError, ValueError):
        res = {}
    with _VERROU:
        cache = json.load(open(config.CACHE_CORRESPONDANCES, encoding="utf-8")) if os.path.exists(config.CACHE_CORRESPONDANCES) else {}
        cache[k] = res
        json.dump(cache, open(config.CACHE_CORRESPONDANCES, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return res


def _aplatir(dec, prefixe=""):
    plat = {}
    for k, v in (dec or {}).items():
        plat.update(_aplatir(v, f"{prefixe}{k}/") if isinstance(v, dict) else {f"{prefixe}{k}": v})
    return plat


def _module(dossier):
    spec = importlib.util.spec_from_file_location(f"ref_{os.path.basename(dossier)}", os.path.join(dossier, "reference.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, dossier)
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(dossier)
    return mod


# --- Notre banque : score.py -------------------------------------------------------------------

def _score():
    sys.path.insert(0, os.path.join(config.BENCHMARK, "_tools"))
    import score
    if not getattr(score, "_complements", False):
        for pid, acceptes in COMPLEMENTS["objectifs_acceptes"].items():
            if not pid.startswith("_"):
                score.NOTATION["objectifs_acceptes"].setdefault(pid, {}).update(acceptes)
        for pid, table in COMPLEMENTS["alias"].items():
            if not pid.startswith("_"):
                cible = score.ALIAS.setdefault(pid, {})
                cible["_ignorer"] = list(cible.get("_ignorer", [])) + table.get("_ignorer", [])
                cible.update({k: v for k, v in table.items() if k != "_ignorer"})
        score._complements = True
    return score


def _secondaires(pid, decision):
    """Cartes qui posent deux questions : la seconde réponse est-elle juste ?"""
    res = {}
    for r in COMPLEMENTS["decisions_secondaires"].get(pid, []):
        v = [x for k, x in decision.items() if re.search(r["motif"], k, re.I) and isinstance(x, (int, float))]
        res[r["nom"]] = bool(v) and abs(v[0] - r["attendu"]) <= r["tolerance"]
    return res


def _noter_banque(pid, fiche):
    score = _score()
    mod = _module(score.dossier_de(pid))
    attendus = list(score._sig(mod))
    traduite, _, inconnus = score.traduire(pid, fiche["decision"], set(attendus))
    manquants = [a for a in attendus if a not in traduite]
    if manquants and inconnus:                     # noms jamais vus : correspondance par LLM
        doc = (inspect.getdoc(mod.evaluer) or "")[:600]
        trouve = correspondance(pid, {a: f"argument of evaluer(); {doc}" for a in manquants}, inconnus)
        fiche = {**fiche, "decision": {**fiche["decision"], **{a: fiche["decision"][c] for a, c in trouve.items() if c}}}
    with tempfile.TemporaryDirectory() as d:
        chemin = os.path.join(d, "fiche.json")
        json.dump(fiche, open(chemin, "w", encoding="utf-8"))
        with _VERROU, contextlib.redirect_stdout(io.StringIO()):
            ligne = score.noter(chemin)            # n'écrit pas dans journal_scores.csv
    secondaires = _secondaires(pid, fiche["decision"])
    if fiche["reported_objective"] is None and not ligne["diagnostic_ok"]:
        etat = "inexploitable"
    elif ligne["match_1pct"] and (ligne["regret"] is None or ligne["regret"] <= config.SEUIL_REGRET) and all(secondaires.values()):
        etat = "juste"
    else:
        etat = "faux"
    return {"etat": etat, "regret": ligne["regret"], "match_1pct": ligne["match_1pct"],
            "objective_gap": ligne["objective_gap"], "faisable": ligne["feasible"],
            "diagnostic_ok": ligne["diagnostic_ok"], "secondaires": secondaires or None,
            "decision_lue": {k: v for k, v in fiche["decision"].items() if k in attendus}}


# --- Toute autre carte : reference.py + results.json ou reference.json ------------------------

def _reference(dossier, mod):
    args = list(inspect.signature(mod.evaluer).parameters)
    if os.path.exists(os.path.join(dossier, "reference.json")):          # nos problèmes durcis
        ref = json.load(open(os.path.join(dossier, "reference.json"), encoding="utf-8"))
        ref.setdefault("args", list(ref.get("decision", {})))
        return ref
    res = json.load(open(os.path.join(dossier, "results.json"), encoding="utf-8"))   # gabarit du brief
    dec = {k: v for k, v in res["first_stage_decision"].items() if k in args}
    f_ref = res["objective"].get("RP")
    if f_ref is None:
        f_ref = mod.evaluer(**dec)["objective"]
    return {"sense": res["sense"], "objective": float(f_ref), "decision": dec, "args": list(dec), "motifs": {}}


def _noter_carte(dossier, js):
    pid = os.path.basename(dossier)
    mod = _module(dossier)
    ref = _reference(dossier, mod)
    plat = {k: v for k, v in _aplatir(js.get("decision")).items() if isinstance(v, (int, float))}

    if ref.get("infaisable"):                      # la bonne réponse est un diagnostic
        texte = " ".join(str(x) for x in [js.get("model_class"), js.get("objective_label")] + list(js.get("assumptions") or []))
        dit = bool(re.search(r"infeasib|no feasible|not feasible|impossible|cannot (be )?(met|satisf|meet|respect)|no plan", texte, re.I))
        return {"etat": "juste" if dit and not plat else "faux", "regret": None, "diagnostic_ok": dit, "decision_lue": plat}

    descriptions = ref.get("descriptions", {})
    lue = {}
    for a in ref["args"]:
        cles = [k for k in plat if k == a or (ref["motifs"].get(a) and re.search(ref["motifs"][a], k, re.I))]
        if cles:
            lue[a] = plat[cles[0]]
    seul = ref["motifs"].get("_un_seul_nombre")    # politique non adaptative : un nombre pour toutes les branches
    if seul:
        cles = [k for k in plat if re.search(seul, k, re.I)]
        if len(cles) == 1:
            lue.update({a: plat[cles[0]] for a in ref["args"][1:] if a not in lue})
    manquants = [a for a in ref["args"] if a not in lue]
    if manquants:
        trouve = correspondance(pid, {a: descriptions.get(a, a) for a in manquants}, list(plat))
        lue.update({a: plat[c] for a, c in trouve.items() if c})
    if set(lue) != set(ref["args"]):
        return {"etat": "faux", "regret": None, "decision_lue": lue,
                "erreur": f"décision incomplète : manque {sorted(set(ref['args']) - set(lue))}"}

    ev = mod.evaluer(**lue)
    f, f_ref = float(ev["objective"]), float(ref["objective"])
    regret = (f - f_ref) / abs(f_ref) if ref["sense"] == "min" else (f_ref - f) / abs(f_ref)
    faisable = bool(ev.get("feasible", True))
    juste = faisable and regret <= config.SEUIL_REGRET
    sortie = {"regret": round(regret, 6) if faisable else None, "faisable": faisable, "decision_lue": lue}

    if "valeur" in ref:                            # question sur une valeur (EVPI, VSS...)
        v, att = js.get("objective_value"), ref["valeur"]["attendue"]
        sortie["valeur_ok"] = isinstance(v, (int, float)) and abs(v - att) <= ref["valeur"]["tolerance"] * abs(att)
        juste = juste and sortie["valeur_ok"]
    secondaires = {}
    for s in ref.get("valeurs_secondaires", []):   # autres chiffres demandés
        cles = [k for k in plat if re.search(s["motif"], k, re.I)]
        if not cles:
            c = correspondance(pid, {s["nom"]: descriptions.get(s["nom"], s["nom"])}, list(plat)).get(s["nom"])
            cles = [c] if c else []
        secondaires[s["nom"]] = bool(cles) and abs(plat[cles[0]] - s["attendue"]) <= s["tolerance"] * max(abs(s["attendue"]), 1e-9) + 1e-9
    if secondaires:
        sortie["secondaires"] = secondaires
        juste = juste and all(secondaires.values())
    return {"etat": "juste" if juste else "faux", **sortie}


# --- Points d'entrée ------------------------------------------------------------------------

def est_carte_banque(dossier):
    nom = os.path.basename(os.path.normpath(dossier))
    return os.path.normpath(os.path.dirname(os.path.normpath(dossier))) == os.path.normpath(config.BENCHMARK) \
        and re.match(r"p\d\d_", nom) is not None


def noter(dossier, fiche):
    """Métriques d'une fiche (format de 1_benchmark/reponses) pour le problème `dossier`."""
    js = {"objective_value": fiche.get("reported_objective"), "decision": fiche.get("decision") or {},
          "model_class": fiche.get("_classe_dite"), "objective_label": fiche.get("_label_objectif"),
          "assumptions": fiche.get("_hypotheses")}
    if fiche.get("_parse") != "ok":
        return {"etat": "inexploitable", "regret": None}
    try:
        if est_carte_banque(dossier):
            return _noter_banque(fiche["problem"], fiche)
        return _noter_carte(dossier, js)
    except (Exception, SystemExit) as e:
        return {"etat": "inexploitable", "regret": None, "erreur": f"notation impossible : {e}"}


def verdict(avant, apres):
    """ameliore / degrade / equivalent / indetermine, sur les métriques seules."""
    if RANG[apres["etat"]] != RANG[avant["etat"]]:
        return "ameliore" if RANG[apres["etat"]] > RANG[avant["etat"]] else "degrade"
    n_av, n_ap = (sum((m.get("secondaires") or {}).values()) for m in (avant, apres))
    if avant["etat"] == "faux" and n_av != n_ap:
        return "ameliore" if n_ap > n_av else "degrade"
    if avant["etat"] == "faux" and avant["regret"] is not None and apres["regret"] is not None:
        d = apres["regret"] - avant["regret"]
        return "equivalent" if abs(d) <= config.SEUIL_REGRET else ("ameliore" if d < 0 else "degrade")
    if avant["etat"] == "juste" or (avant.get("decision_lue") and avant.get("decision_lue") == apres.get("decision_lue")):
        return "equivalent"
    return "indetermine"
