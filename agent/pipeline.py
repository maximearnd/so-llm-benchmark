"""La pipeline du bonus, en quatre fonctions.

    cas = analyser(dossier)            contrôles + feedback de l'agent correctif -> sortie/
    nouveau = reessayer(dossier)       renvoie le feedback au résolveur -> dossier du tour suivant
    jugement = juger(avant, apres)     la réponse s'est-elle améliorée ? -> sortie/jugement.json
    boucler(dossier, tours)            enchaîne les trois

Un dossier de cas contient :
    prompt.txt        le prompt initial envoyé au résolveur (obligatoire)
    reponse.md        sa réponse complète (obligatoire)
    infos.json        {"probleme": "P11", "modele": ..., "strategie": ..., "tour": 1} (facultatif)
    conversation.json l'historique des tours précédents (créé par reessayer)
Tout ce que la pipeline produit va dans <dossier>/sortie/.
"""
import json
import os
import time

import controles
import juge as _juge
import llm
import reglages
from execution import executer, extraire_code, extraire_json


def _lire(dossier, nom, defaut=None):
    chemin = os.path.join(dossier, nom)
    if not os.path.exists(chemin):
        return defaut
    texte = open(chemin, encoding="utf-8").read()
    return json.loads(texte) if nom.endswith(".json") else texte


def _ecrire(dossier, nom, contenu):
    os.makedirs(os.path.join(dossier, "sortie"), exist_ok=True)
    chemin = os.path.join(dossier, "sortie", nom)
    with open(chemin, "w", encoding="utf-8") as f:
        if isinstance(contenu, str):
            f.write(contenu)
        else:
            json.dump(contenu, f, indent=2, ensure_ascii=False)


def charger(dossier):
    """Lit le dossier, extrait le JSON et le code, exécute le code. Aucun appel LLM."""
    cas = {"dossier": dossier, "nom": os.path.basename(os.path.normpath(dossier)),
           "prompt": _lire(dossier, "prompt.txt"), "reponse": _lire(dossier, "reponse.md"),
           "infos": _lire(dossier, "infos.json", {}),
           "conversation": _lire(dossier, "conversation.json", [])}
    if cas["prompt"] is None or cas["reponse"] is None:
        raise FileNotFoundError(f"{dossier} doit contenir prompt.txt et reponse.md")
    cas["json"], cas["erreur_json"] = extraire_json(cas["reponse"])
    cas["code"] = extraire_code(cas["reponse"])
    cas["execution"] = executer(cas["code"]) if cas["code"] else None
    return cas


def feedback_agent(cas):
    """L'agent correctif : rédige le message à renvoyer au résolveur, à partir des contrôles."""
    lignes = [f"- [{'OK' if r['ok'] else 'ÉCHEC'}] {r['nom']} ({r['code']}) : {r['preuve']}"
              for r in cas["controles"] if r["ok"] is not None]
    gabarit = open(reglages.INSTRUCTIONS_AGENT, encoding="utf-8").read()
    prompt = gabarit.format(enonce=cas["prompt"], reponse=cas["reponse"],
                            controles="\n".join(lignes) or "(aucun contrôle applicable)")
    texte, brut = llm.appeler([{"role": "user", "content": prompt}], reglages.MODELE_AGENT)
    return texte.strip(), {"prompt": prompt, "brut": brut}


def analyser(dossier, avec_llm=True):
    """Contrôles + feedback. Écrit sortie/controles.json, sortie/feedback.md, sortie/rapport.json.
    avec_llm=False : contrôles seuls, gratuit, pour développer les contrôles."""
    cas = charger(dossier)
    cas["controles"] = controles.lancer(cas)
    _ecrire(dossier, "code_extrait.py", cas["code"] or "# aucun code dans la réponse\n")
    _ecrire(dossier, "execution.json", cas["execution"] or {})
    _ecrire(dossier, "controles.json", cas["controles"])
    cas["feedback"] = None
    if avec_llm:
        cas["feedback"], appel = feedback_agent(cas)
        _ecrire(dossier, "feedback.md", cas["feedback"])
        _ecrire(dossier, "appel_agent.json", appel)
    _ecrire(dossier, "rapport.json", {
        "cas": cas["nom"], "date": time.strftime("%Y-%m-%dT%H:%M:%S"), "infos": cas["infos"],
        "modele_agent": reglages.MODELE_AGENT if avec_llm else None,
        "echecs": [r["nom"] for r in cas["controles"] if r["ok"] is False],
        "controles": cas["controles"], "feedback": cas["feedback"]})
    return cas


def reessayer(dossier):
    """Renvoie le feedback au résolveur, dans la même conversation. Crée le dossier du tour
    suivant (<dossier>_t2, _t3...), qui est lui-même un dossier de cas analysable."""
    cas = charger(dossier)
    feedback = _lire(os.path.join(dossier, "sortie"), "feedback.md")
    if not feedback:
        raise FileNotFoundError("pas de sortie/feedback.md : lancer analyser(dossier) avant")
    historique = cas["conversation"] or [{"role": "user", "content": cas["prompt"]}]
    messages = historique + [{"role": "assistant", "content": cas["reponse"]},
                             {"role": "user", "content": feedback}]
    texte, brut = llm.appeler(messages, reglages.MODELE_RESOLVEUR)
    tour = int(cas["infos"].get("tour", 1)) + 1
    racine = cas["infos"].get("racine", cas["nom"])
    nouveau = os.path.join(os.path.dirname(os.path.normpath(dossier)), f"{racine}_t{tour}")
    os.makedirs(nouveau, exist_ok=True)
    open(os.path.join(nouveau, "prompt.txt"), "w", encoding="utf-8").write(cas["prompt"])
    open(os.path.join(nouveau, "reponse.md"), "w", encoding="utf-8").write(texte)
    json.dump(messages, open(os.path.join(nouveau, "conversation.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    json.dump({**cas["infos"], "tour": tour, "parent": cas["nom"], "racine": racine,
               "modele_resolveur": brut.get("model", reglages.MODELE_RESOLVEUR)},
              open(os.path.join(nouveau, "infos.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return nouveau


def juger(dossier_avant, dossier_apres, avec_llm=None):
    """Écrit le verdict dans <dossier_apres>/sortie/jugement.json et le renvoie."""
    j = _juge.juger(charger(dossier_avant), charger(dossier_apres), avec_llm)
    j["avant"], j["apres"] = dossier_avant, dossier_apres
    _ecrire(dossier_apres, "jugement.json", j)
    return j


def boucler(dossier, tours=1, avec_juge_llm=None):
    """analyser -> reessayer -> juger, `tours` fois. Renvoie la liste des jugements."""
    jugements, courant = [], dossier
    for _ in range(tours):
        cas = analyser(courant)
        if reglages.MARQUEUR_RIEN_A_CORRIGER in cas["feedback"]:
            break  # l'agent n'a rien trouvé à corriger
        suivant = reessayer(courant)
        analyser(suivant, avec_llm=False)
        jugements.append(juger(dossier, suivant, avec_juge_llm))
        courant = suivant
    return jugements
