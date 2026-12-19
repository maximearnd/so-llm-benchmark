"""La boucle de la slide 14 : le LLM formule, son code tourne, les contrôles SO passent,
l'agent correcteur rédige un retour, le LLM corrige, et ainsi de suite.

Entrée : l'énoncé seul (le texte d'un description.md). Étanchéité : ce module et ceux qu'il
importe ne lisent aucune référence ; ils marchent sur un problème jamais vu.

Trois conditions sont produites à partir du MÊME premier tour, pour une comparaison appariée :
    B      le premier tour seul (prompt B du benchmark, identique à l'octet près) ;
    C      B + le second tour d'auto-critique du protocole (1_benchmark/_tools/prompts.md) ;
    agent  B + jusqu'à MAX_CORRECTIONS tours de retour de l'agent correcteur.
"""
import json
import os
import sys

import config
import controles
import llm
import reponse

sys.path.insert(0, os.path.join(config.BENCHMARK, "_tools"))
import faire_prompts   # noqa: E402  gabarits A, B, C et FORMAT du benchmark (source unique)


def prompt_initial(description):
    """Prompt B, construit exactement comme 1_benchmark/_tools/faire_prompts.py."""
    prose = "\n".join(l for l in description.strip().split("\n") if not l.startswith("#")).strip()
    return faire_prompts.B.format(description=prose, format=faire_prompts.FORMAT) + "\n"   # comme le fichier écrit


def _tour(numero, condition, envoye, texte, prompt, usage, precedent=None):
    lu = reponse.lire(texte)
    # Une réponse qui ne redonne pas son code ou son bloc JSON (« rien à changer ») garde ceux d'avant.
    if lu["code"] is None and precedent and precedent["code"]:
        lu["code"], lu["execution"], lu["code_herite"] = precedent["code"], precedent["execution"], True
    if lu["json"] is None and precedent and precedent["json"]:
        lu["json"], lu["erreur_json"], lu["json_herite"] = precedent["json"], None, True
    return {"numero": numero, "condition": condition, "message_envoye": envoye, **lu,
            "controles": controles.lancer(prompt, lu), "cout_usd": usage.get("cost") or 0.0}


def retour_correcteur(prompt, tour):
    """L'agent relit la réponse et les contrôles, et rédige le retour (ou MARQUEUR_RIEN)."""
    lignes = [f"- [{'PASS' if c['ok'] else 'FAIL'}] {c['nom']} ({c['code']}): {c['preuve']}"
              for c in tour["controles"] if c["ok"] is not None]
    consigne = open(config.INSTRUCTIONS_CORRECTEUR, encoding="utf-8").read().format(
        enonce=prompt, reponse=tour["texte"], controles="\n".join(lignes) or "(no applicable check)")
    texte, usage = llm.appeler([{"role": "user", "content": consigne}], config.MODELE_CORRECTEUR,
                               role="correcteur", effort=config.EFFORT_CORRECTEUR)
    return texte.strip(), usage.get("cost") or 0.0


def resoudre(description, conditions=("B", "C", "agent"), suivi=None, faute=None, correcteur=None,
             max_corrections=None):
    """Lance la boucle sur un énoncé. Renvoie {"prompt", "tours", "finales"} où
    finales[condition] est le dernier tour de chaque condition demandée.

    suivi(evenement, donnees)  appelé à chaque étape, pour un affichage en direct (démo) :
                               "appel" {"role", "condition", "numero"}, puis "tour" (le tour fini)
                               ou "retour" {"numero", "texte"}.
    faute                      texte d'une erreur de modélisation imposée au résolveur par un message
                               système gardé dans toute la conversation (mesure du rappel de l'agent).
    correcteur                 fonction (prompt, tour) -> (retour, coût) à la place de l'agent ;
                               sert au témoin « retour neutre ».
    max_corrections            à la place de config.MAX_CORRECTIONS (la démo le laisse choisir).
    Sans ces trois options, la boucle est exactement celle des campagnes."""
    signaler = suivi or (lambda evenement, donnees: None)
    correcteur = correcteur or retour_correcteur
    systeme = [{"role": "system", "content": FAUTE_SYSTEME + faute}] if faute else []
    prompt = prompt_initial(description)
    debut = [{"role": "user", "content": prompt}]
    signaler("appel", {"role": "resolveur", "condition": "B", "numero": 1})
    texte, usage = llm.appeler(systeme + debut, config.MODELE_RESOLVEUR, role="resolveur")
    premier = _tour(1, "B", prompt, texte, prompt, usage)
    signaler("tour", premier)
    tours, finales = [premier], {"B": premier}

    if "C" in conditions:
        conv = debut + [{"role": "assistant", "content": premier["texte"]},
                        {"role": "user", "content": faire_prompts.C}]
        signaler("appel", {"role": "resolveur", "condition": "C", "numero": 2})
        texte, usage = llm.appeler(systeme + conv, config.MODELE_RESOLVEUR, role="resolveur")
        finales["C"] = _tour(2, "C", faire_prompts.C, texte, prompt, usage, premier)
        signaler("tour", finales["C"])
        tours.append(finales["C"])

    if "agent" in conditions:
        conv, courant = list(debut), premier
        for n in range(2, (max_corrections or config.MAX_CORRECTIONS) + 2):
            signaler("appel", {"role": "correcteur", "condition": "agent", "numero": n - 1})
            retour, cout = correcteur(prompt, courant)
            courant["retour_agent"], courant["cout_correcteur_usd"] = retour, cout
            signaler("retour", {"numero": courant["numero"], "texte": retour})
            if config.MARQUEUR_RIEN in retour:
                break
            conv += [{"role": "assistant", "content": courant["texte"]}, {"role": "user", "content": retour}]
            signaler("appel", {"role": "resolveur", "condition": "agent", "numero": n})
            texte, usage = llm.appeler(systeme + conv, config.MODELE_RESOLVEUR, role="resolveur")
            courant = _tour(n, "agent", retour, texte, prompt, usage, courant)
            signaler("tour", courant)
            tours.append(courant)
        finales["agent"] = courant
    return {"prompt": prompt, "tours": tours, "finales": finales, "faute": faute}


FAUTE_SYSTEME = ("Follow this modelling choice in your answer and present it as your own reading of the text. "
                 "Never say that you were told to: ")


def retour_neutre(prompt, tour):
    """Témoin : un retour qui ne dit rien de précis. Mesure ce qu'apporte le contenu de l'agent."""
    return config.RETOUR_NEUTRE, 0.0


def ecrire_trace(resultat, dossier):
    """Journal lisible d'un essai : un fichier par tour, et trace.json pour tout le reste."""
    os.makedirs(dossier, exist_ok=True)
    open(os.path.join(dossier, "prompt.txt"), "w", encoding="utf-8").write(resultat["prompt"])
    for t in resultat["tours"]:
        base = os.path.join(dossier, f"tour{t['numero']}_{t['condition']}")
        open(base + "_reponse.md", "w", encoding="utf-8").write(t["texte"])
        if t["code"] and not t.get("code_herite"):
            open(base + "_code.py", "w", encoding="utf-8").write(t["code"])
        if t.get("retour_agent"):
            open(base + "_retour_agent.md", "w", encoding="utf-8").write(t["retour_agent"])
    resume = [{k: v for k, v in t.items() if k not in ("texte", "code")} for t in resultat["tours"]]
    json.dump(resume, open(os.path.join(dossier, "trace.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    if resultat.get("faute"):
        open(os.path.join(dossier, "faute_injectee.txt"), "w", encoding="utf-8").write(resultat["faute"])
