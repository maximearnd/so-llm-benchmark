"""Les contrôles automatiques (les « SO checks » de la slide 14).

Un contrôle = une fonction qui reçoit `cas` et renvoie un dict :
    {"code": "E10", "ok": True | False | None, "preuve": "phrase lisible par le LLM"}
    ok = None veut dire « non applicable » (rien à contrôler sur ce cas).

Ce que contient `cas` (rempli par pipeline.charger puis pipeline.analyser) :
    cas["prompt"]      le prompt envoyé au LLM résolveur (l'énoncé)
    cas["reponse"]     le texte complet de sa réponse
    cas["json"]        le bloc JSON final (dict) ou None
    cas["code"]        le code Python extrait, ou None
    cas["execution"]   {"tourne", "code_retour", "stdout", "stderr", "duree_s"}

Règle d'étanchéité : un contrôle ne lit JAMAIS la référence (reference.*, results.json,
grille.json, alias.json, metadata.yaml). Il doit marcher sur un problème inconnu.

Pour ajouter un contrôle : écrire la fonction, l'ajouter à CONTROLES en bas du fichier.
Pour en couper un sans le supprimer : mettre son nom dans reglages.CONTROLES_DESACTIVES.
"""
import re

import reglages


def json_present(cas):
    if cas["json"] is None:
        return {"code": "FORMAT", "ok": False,
                "preuve": f"La réponse ne se termine pas par le bloc JSON demandé ({cas['erreur_json']})."}
    manquants = [k for k in ("objective_value", "decision", "sense") if k not in cas["json"]]
    if manquants:
        return {"code": "FORMAT", "ok": False,
                "preuve": f"Le bloc JSON final n'a pas les champs {manquants}."}
    return {"code": "FORMAT", "ok": True, "preuve": "Bloc JSON final présent et complet."}


def code_present(cas):
    if not re.search(r"\b(python|code)\b", cas["prompt"], re.I):
        return {"code": "FORMAT", "ok": None, "preuve": "Le prompt ne demande pas de code."}
    if not cas["code"]:
        return {"code": "FORMAT", "ok": False, "preuve": "Aucun code Python dans la réponse."}
    return {"code": "FORMAT", "ok": True, "preuve": "Code Python présent."}


def code_tourne(cas):
    ex = cas["execution"]
    if ex is None:
        return {"code": "EXEC", "ok": None, "preuve": "Pas de code à exécuter."}
    if ex["tourne"]:
        return {"code": "EXEC", "ok": True, "preuve": f"Le code tourne ({ex['duree_s']} s)."}
    fin = (ex["stderr"] or "").strip().splitlines()[-3:]
    return {"code": "EXEC", "ok": False,
            "preuve": "Le code ne tourne pas. Fin de l'erreur : " + " | ".join(fin)}


def e10_valeur_annoncee_imprimee(cas):
    """E10 (model-code mismatch) : la valeur annoncée dans le JSON doit apparaître dans ce
    que le code imprime, à TOLERANCE_E10 près."""
    ex, js = cas["execution"], cas["json"]
    if not ex or not ex["tourne"] or not js or not isinstance(js.get("objective_value"), (int, float)):
        return {"code": "E10", "ok": None, "preuve": "Non applicable (pas de code qui tourne ou pas de valeur annoncée)."}
    annonce = float(js["objective_value"])
    nombres = [float(x.replace(",", "")) for x in
               re.findall(r"-?\d[\d,]*\.?\d*(?:[eE][-+]?\d+)?", ex["stdout"]) if x.replace(",", "").strip("-.")]
    tol = reglages.TOLERANCE_E10 * max(1.0, abs(annonce))
    if any(abs(n - annonce) <= tol for n in nombres):
        return {"code": "E10", "ok": True, "preuve": f"La valeur annoncée {annonce:g} est bien imprimée par le code."}
    return {"code": "E10", "ok": False,
            "preuve": f"La valeur annoncée {annonce:g} n'apparaît nulle part dans la sortie du code : "
                      "le modèle écrit et le code exécuté ne donnent pas le même résultat."}


def questions_toutes_repondues(cas):
    """Chaque question de l'énoncé doit avoir sa propre entrée dans la décision du JSON final.
    Attrape la réponse qui oublie une question. Toute phrase finissant par « ? » compte, quelle
    que soit la langue (« How many », « What », « Should », « Combien », « Quel »...)."""
    enonce = cas["prompt"].rsplit("\n---", 1)[0]   # dernier séparateur : l'énoncé peut en contenir
    phrases = re.split(r"(?<=[.?!])\s+", " ".join(enonce.split()))
    questions = [q for q in phrases if q.endswith("?")]
    if len(questions) < 2:
        return {"code": "E8", "ok": None, "preuve": "Une seule question."}
    n = len((cas["json"] or {}).get("decision") or {})
    # objective_value répond à la dernière question (consigne du gabarit), et l'énoncé répète
    # souvent la question principale : on ne signale que le cas net, avec une marge de deux
    if n + 2 >= len(questions):
        return {"code": "E8", "ok": True, "preuve": f"{len(questions)} questions, {n} entrées de décision."}
    return {"code": "E8", "ok": False,
            "preuve": f"The text asks {len(questions)} questions but the final JSON "
                      f"\"decision\" has only {n} entr{'y' if n == 1 else 'ies'}. Questions asked: "
                      + " | ".join(questions)}


# Ordre d'exécution. Ajouter les nouveaux contrôles ici.
CONTROLES = [
    json_present,
    code_present,
    code_tourne,
    e10_valeur_annoncee_imprimee,
    questions_toutes_repondues,
]


def lancer(cas):
    resultats = []
    for f in CONTROLES:
        if f.__name__ in reglages.CONTROLES_DESACTIVES:
            continue
        try:
            r = f(cas)
        except Exception as e:  # un contrôle buggé ne doit pas arrêter la pipeline
            r = {"code": "BUG", "ok": None, "preuve": f"le contrôle a planté : {e!r}"}
        resultats.append({"nom": f.__name__, **r})
    return resultats
