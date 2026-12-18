"""Data for the demo: replay cases, campaign results, evaluation of a run.

A "run" is one dict, the same for a replayed case and a live run, so that one component
(frise.py) draws both:
    {"titre", "pid", "enonce", "faute", "correcteur": "agent" | "neutre",
     "tours": [tour, ...]            # as built by boucle._tour, plus "retour_agent" when reviewed
     "evaluation": {"B1": metrics, "agent2": metrics, ...}   # empty without a reference
     "histoire", "source"}
"""
import csv
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))          # the final version: boucle, notation, config...

import campagne   # noqa: E402
import config     # noqa: E402
import controles  # noqa: E402
import notation   # noqa: E402

REJEU = os.path.join(ICI, "rejeu")
VITRINE = json.load(open(os.path.join(ICI, "vitrine.json"), encoding="utf-8"))


# --- Problems ------------------------------------------------------------------------------

def problemes():
    """{id: (title, folder)} for every problem with a statement: our bank, then the hard set."""
    sortie = {}
    for racine in (config.BENCHMARK, os.path.join(config.REPO, "agent", "problemes")):
        for d in sorted(os.listdir(racine)):
            chemin = os.path.join(racine, d)
            if os.path.isfile(os.path.join(chemin, "description.md")) and d[:1].lower() in "px" and d[1:3].isdigit():
                titre = premiere_phrase(enonce(chemin))
                sortie[d[:3].upper()] = (titre, chemin)
    return sortie


def premiere_phrase(texte, longueur=90):
    prose = " ".join(l for l in texte.split("\n") if l.strip() and not l.startswith("#"))
    phrase = prose.split(". ")[0].strip()
    return phrase if len(phrase) <= longueur else phrase[:longueur].rsplit(" ", 1)[0] + "…"


def enonce(dossier):
    return open(os.path.join(dossier, "description.md"), encoding="utf-8").read()


def fautes():
    return {k: v for k, v in json.load(open(config.FAUTES, encoding="utf-8")).items() if not k.startswith("_")}


# --- Evaluation (reads the reference: only after the loop has finished) -----------------------

def cle(tour):
    return f"{tour['condition']}{tour['numero']}"


def evaluer(pid, dossier, tours):
    """Metrics of each round against the reference, or {} if the problem has none."""
    if not dossier or not os.path.exists(os.path.join(dossier, "reference.py")):
        return {}
    return {cle(t): notation.noter(dossier, campagne.fiche(pid, t["condition"], 1, t, 1, 0, ""))
            for t in tours}


# --- Replay cases --------------------------------------------------------------------------

def cas_rejeu():
    """Replay cases in the order of vitrine.json, those that exist."""
    sortie = []
    for c in VITRINE["cas"]:
        chemin = os.path.join(REJEU, c["fichier"])
        if os.path.exists(chemin):
            sortie.append({**c, **json.load(open(chemin, encoding="utf-8"))})
    return sortie


def run_depuis_trace(dossier_trace, pid, correcteur="agent"):
    """Rebuilds a run from a campaign trace folder (trace.json + one file per round)."""
    tours = json.load(open(os.path.join(dossier_trace, "trace.json"), encoding="utf-8"))
    prompt = open(os.path.join(dossier_trace, "prompt.txt"), encoding="utf-8").read()
    precedent = None
    for t in tours:
        base = os.path.join(dossier_trace, f"tour{t['numero']}_{t['condition']}")
        t["texte"] = open(base + "_reponse.md", encoding="utf-8").read()
        if os.path.exists(base + "_code.py"):
            t["code"] = open(base + "_code.py", encoding="utf-8").read()
        else:
            t["code"] = precedent["code"] if t.get("code_herite") and precedent else None
        t["controles"] = controles.lancer(prompt, t)   # deterministic: same verdicts, current wording
        if t["condition"] != "C":
            precedent = t
    faute = os.path.join(dossier_trace, "faute_injectee.txt")
    titre, dossier = problemes()[pid]
    return {"titre": titre, "pid": pid, "enonce": enonce(dossier), "correcteur": correcteur,
            "faute": open(faute, encoding="utf-8").read() if os.path.exists(faute) else None,
            "tours": tours, "evaluation": evaluer(pid, dossier, tours)}


# --- Campaign results ----------------------------------------------------------------------

def campagnes():
    """Campaigns listed in vitrine.json that have results: [(meta, rows)]."""
    sortie = []
    for c in VITRINE["campagnes"]:
        chemin = os.path.join(config.RESULTATS, c["dossier"], "notes.csv")
        if os.path.exists(chemin):
            with open(chemin, encoding="utf-8") as f:
                lignes = list(csv.DictReader(f))
            for l in lignes:
                l["regret"] = float(l["regret"]) if l["regret"] not in ("", "None") else None
                l["tours"], l["cout_usd"] = int(l["tours"]), float(l["cout_usd"])
            sortie.append((c, lignes))
    return sortie


def paires(lignes, condition):
    """(B row, condition row) for each problem and run."""
    base = {(l["probleme"], l["essai"]): l for l in lignes if l["condition"] == "B"}
    return [(base[(l["probleme"], l["essai"])], l) for l in lignes
            if l["condition"] == condition and (l["probleme"], l["essai"]) in base]


def verdict(b, apres):
    return notation.verdict({"etat": b["etat"], "regret": b["regret"]}, {"etat": apres["etat"], "regret": apres["regret"]})


def chiffres_cles():
    """Headline numbers for the overview, computed from the campaign files."""
    par_nom = {c["dossier"]: l for c, l in campagnes()}
    out = {}
    for nom, bras in (("fautes", "agent"), ("fautes_neutre", "neutre")):
        if nom in par_nom:
            p = paires(par_nom[nom], "agent")
            out[bras] = (sum(b["etat"] != "juste" and a["etat"] == "juste" for b, a in p),
                         sum(b["etat"] != "juste" for b, a in p))
    p = [x for c, lignes in campagnes() if c["degradation"] for x in paires(lignes, "agent")]
    out["justes"] = sum(b["etat"] == "juste" for b, a in p)
    out["degradees"] = sum(b["etat"] == "juste" and a["etat"] != "juste" for b, a in p)
    agent = [r for c, lignes in campagnes() if c.get("bras") != "neutre" for r in lignes if r["condition"] == "agent"]
    if agent:
        out["cout_moyen"] = sum(l["cout_usd"] for l in agent) / len(agent)
        out["tours_moyens"] = sum(l["tours"] for l in agent) / len(agent)
    return out
