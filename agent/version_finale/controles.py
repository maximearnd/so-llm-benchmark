"""Contrôles automatiques (les « SO checks » de la slide 14), déterministes et gratuits.

Un contrôle reçoit le prompt et la réponse lue (reponse.lire) et renvoie
    {"code": ..., "ok": True | False | None, "preuve": "phrase renvoyée au LLM"}
None veut dire « non applicable ». Les preuves des contrôles échoués sont transmises à
l'agent correcteur, qui les reprend dans son retour.

Étanchéité : un contrôle ne lit jamais de référence. Il doit marcher sur un problème inconnu.
"""
import re

import config


def json_present(prompt, rep):
    if rep["json"] is None:
        return "FORMAT", False, f"La réponse ne se termine pas par le bloc JSON demandé ({rep['erreur_json']})."
    manquants = [k for k in ("objective_value", "decision", "sense") if k not in rep["json"]]
    if manquants:
        return "FORMAT", False, f"Le bloc JSON final n'a pas les champs {manquants}."
    return "FORMAT", True, "Bloc JSON final présent et complet."


def code_present(prompt, rep):
    if not re.search(r"\b(python|code)\b", prompt, re.I):
        return "FORMAT", None, "Le prompt ne demande pas de code."
    if not rep["code"]:
        return "FORMAT", False, "Aucun code Python dans la réponse."
    return "FORMAT", True, "Code Python présent."


def code_tourne(prompt, rep):
    ex = rep["execution"]
    if ex is None:
        return "EXEC", None, "Pas de code à exécuter."
    if ex["tourne"]:
        return "EXEC", True, f"Le code tourne ({ex['duree_s']} s)."
    fin = (ex["stderr"] or "").strip().splitlines()[-3:]
    return "EXEC", False, "Le code ne tourne pas. Fin de l'erreur : " + " | ".join(fin)


def valeur_annoncee_imprimee(prompt, rep):
    """E10 : la valeur annoncée dans le JSON doit figurer dans ce que le code imprime."""
    ex, js = rep["execution"], rep["json"]
    if not ex or not ex["tourne"] or not js or not isinstance(js.get("objective_value"), (int, float)):
        return "E10", None, "Non applicable (pas de code qui tourne ou pas de valeur annoncée)."
    annonce = float(js["objective_value"])
    nombres = [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*(?:[eE][-+]?\d+)?", ex["stdout"])
               if x.replace(",", "").strip("-.")]
    if any(abs(n - annonce) <= config.TOLERANCE_E10 * max(1.0, abs(annonce)) for n in nombres):
        return "E10", True, f"La valeur annoncée {annonce:g} est bien imprimée par le code."
    return "E10", False, (f"La valeur annoncée {annonce:g} n'apparaît nulle part dans la sortie du code : "
                          "le modèle écrit et le code exécuté ne donnent pas le même résultat.")


def questions_toutes_repondues(prompt, rep):
    """E8 : chaque question de l'énoncé (toute phrase en « ? », toute langue) doit avoir son
    entrée dans la décision. objective_value répond à la dernière, et l'énoncé répète souvent
    sa question principale : on ne signale que le cas net, avec une marge de deux."""
    enonce = prompt.rsplit("\n---", 1)[0]          # l'énoncé lui-même peut contenir des « --- »
    phrases = re.split(r"(?<=[.?!])\s+", " ".join(enonce.split()))
    questions = [q for q in phrases if q.endswith("?")]
    if len(questions) < 2:
        return "E8", None, "Une seule question."
    n = len((rep["json"] or {}).get("decision") or {})
    if n + 2 >= len(questions):
        return "E8", True, f"{len(questions)} questions, {n} entrées de décision."
    return "E8", False, (f"The text asks {len(questions)} questions but the final JSON \"decision\" has only "
                         f"{n} entr{'y' if n == 1 else 'ies'}. Questions asked: " + " | ".join(questions))


CONTROLES = [json_present, code_present, code_tourne, valeur_annoncee_imprimee, questions_toutes_repondues]


def lancer(prompt, rep):
    resultats = []
    for controle in CONTROLES:
        try:
            code, ok, preuve = controle(prompt, rep)
        except Exception as e:                     # un contrôle buggé n'arrête pas la boucle
            code, ok, preuve = "BUG", None, f"le contrôle a planté : {e!r}"
        resultats.append({"nom": controle.__name__, "code": code, "ok": ok, "preuve": preuve})
    return resultats
