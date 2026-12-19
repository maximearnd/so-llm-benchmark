"""Lance l'agent correcteur sur une liste de problèmes, écrit les fiches, les note, fait le bilan.

    python campagne.py essai_banque P05 P11 P14 --essais 3
    python campagne.py autre_groupe --banque chemin/vers/leur/benchmark
    python campagne.py demo X03 X05 --conditions B agent
    python campagne.py fautes X03 X05 X09 X17 X18 --faute --conditions B agent
    python campagne.py fautes_neutre X03 X05 X09 X17 X18 --faute --neutre --conditions B agent
    python campagne.py essai_banque --renoter            # renote sans aucun appel au LLM

Un problème se donne par son identifiant (P05 : notre banque ; X05 : 3_problemes_durcis) ou par
le chemin d'un dossier qui contient description.md. --banque prend tous les sous-dossiers
d'un dossier qui ont un description.md (la banque d'un autre groupe, des problèmes inédits).

Sorties dans resultats/<nom>/ :
    fiches/<llm>_<PID>_<condition>_<essai>.json   format de 1_benchmark/reponses : score.py les lit
    traces/<PID>_<essai>/                         chaque tour : réponse, code, retour de l'agent
    notes.csv                                     une ligne par fiche, métriques de la notation
    bilan.md                                      tableau par condition et verdicts appariés
    _config/                                      réglages et instructions figés de la campagne
"""
import argparse
import csv
import glob
import json
import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import boucle
import config
import notation

CONDITIONS = ("B", "C", "agent")


def trouver(probleme):
    """Dossier d'un problème, depuis un identifiant (P05, X05) ou un chemin."""
    if os.path.isfile(os.path.join(probleme, "description.md")):
        return os.path.abspath(probleme)
    racines = {"P": config.BENCHMARK, "X": config.PROBLEMES}
    racine = racines.get(probleme[:1].upper())
    trouves = [d for d in glob.glob(os.path.join(racine, "*_*")) if identifiant(d) == probleme.upper()] if racine else []
    if not trouves:
        raise SystemExit(f"problème introuvable : {probleme}")
    return trouves[0]


def identifiant(dossier):
    return os.path.basename(os.path.normpath(dossier)).split("_")[0].upper()


def fiche(pid, condition, essai, tour, nb_tours, cout, trace):
    """Fiche au format de 1_benchmark/_tools/run_llm.py, plus les champs propres à l'agent."""
    js = tour["json"] or {}
    return {"problem": pid, "llm": config.NOM_LLM, "strategy": condition, "run": essai,
            "executes": bool(tour["execution"] and tour["execution"]["tourne"]),
            "reported_objective": js.get("objective_value"), "decision": js.get("decision") or {},
            "structure": {}, "error_codes": [],
            "_model_slug": config.MODELE_RESOLVEUR, "_sense_dit": js.get("sense"),
            "_classe_dite": js.get("model_class"), "_label_objectif": js.get("objective_label"),
            "_hypotheses": js.get("assumptions"), "_parse": tour["erreur_json"] or "ok",
            "_tours": nb_tours, "_cout_usd": round(cout, 6), "_trace": trace,
            "_controles_echoues": [c["nom"] for c in tour["controles"] if c["ok"] is False]}


def un_essai(dossier, essai, conditions, racine, faute=None, neutre=False):
    pid = identifiant(dossier)
    chemins = {c: os.path.join(racine, "fiches", f"{config.NOM_LLM}_{pid}_{c}_{essai}.json") for c in conditions}
    if all(os.path.exists(p) for p in chemins.values()):
        return pid, essai, "déjà fait"
    t0 = time.time()
    res = boucle.resoudre(open(os.path.join(dossier, "description.md"), encoding="utf-8").read(), conditions,
                          faute=faute, correcteur=boucle.retour_neutre if neutre else None)
    trace = os.path.join("traces", f"{pid}_{essai}")
    boucle.ecrire_trace(res, os.path.join(racine, trace))
    for c in conditions:
        tours = [t for t in res["tours"] if t["condition"] in ("B", c)]
        cout = sum(t["cout_usd"] + (t.get("cout_correcteur_usd", 0) if c == "agent" else 0) for t in tours)
        json.dump(fiche(pid, c, essai, res["finales"][c], len(tours), cout, trace),
                  open(chemins[c], "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return pid, essai, f"{time.time() - t0:.0f} s, {len(res['tours'])} tours"


def noter_tout(racine, dossiers):
    """Note toutes les fiches de la campagne, écrit notes.csv et bilan.md. Aucun appel au
    résolveur ; au plus un petit appel de correspondance des noms, mis en cache."""
    lignes = []
    for chemin in sorted(glob.glob(os.path.join(racine, "fiches", "*.json"))):
        f = json.load(open(chemin, encoding="utf-8"))
        dossier = dossiers.get(f["problem"])
        a_reference = dossier and os.path.exists(os.path.join(dossier, "reference.py"))
        m = notation.noter(dossier, f) if a_reference else {"etat": "non noté", "regret": None}
        lignes.append({"probleme": f["problem"], "essai": f["run"], "condition": f["strategy"],
                       "etat": m["etat"], "regret": m.get("regret"), "match_1pct": m.get("match_1pct"),
                       "executes": f["executes"], "tours": f["_tours"], "cout_usd": f["_cout_usd"],
                       "controles_echoues": ";".join(f["_controles_echoues"]), "erreur": m.get("erreur", ""),
                       "_m": m})
    if not lignes:
        return
    with open(os.path.join(racine, "notes.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=[k for k in lignes[0] if k != "_m"])
        w.writeheader()
        w.writerows({k: v for k, v in l.items() if k != "_m"} for l in lignes)
    open(os.path.join(racine, "bilan.md"), "w", encoding="utf-8").write(bilan(lignes))
    print(bilan(lignes))


def bilan(lignes):
    conds = [c for c in CONDITIONS if any(l["condition"] == c for l in lignes)]
    sortie = ["| Condition | Réponses | Justes | Fausses | Inexploitables | Code qui tourne | Regret moyen | Tours moyens | Coût total ($) |",
              "|---|---|---|---|---|---|---|---|---|"]
    for c in conds:
        ls = [l for l in lignes if l["condition"] == c]
        reg = [l["regret"] for l in ls if l["regret"] is not None]
        compte = {e: sum(l["etat"] == e for l in ls) for e in ("juste", "faux", "inexploitable")}
        sortie.append(f"| {c} | {len(ls)} | {compte['juste']} | {compte['faux']} | {compte['inexploitable']} "
                      f"| {sum(bool(l['executes']) for l in ls)} | {f'{sum(reg) / len(reg):.2%}' if reg else '-'} "
                      f"| {sum(l['tours'] for l in ls) / len(ls):.1f} | {sum(l['cout_usd'] for l in ls):.4f} |")
    base = {(l["probleme"], l["essai"]): l["_m"] for l in lignes if l["condition"] == "B"}
    for c in conds[1:]:
        compte = {}
        for l in lignes:
            if l["condition"] == c and (l["probleme"], l["essai"]) in base and l["etat"] != "non noté":
                v = notation.verdict(base[(l["probleme"], l["essai"])], l["_m"])
                compte[v] = compte.get(v, 0) + 1
        if compte:
            sortie.append(f"\nB → {c} : " + ", ".join(f"{k} {n}" for k, n in sorted(compte.items())))
    return "\n".join(sortie) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("nom", help="nom de la campagne (dossier dans resultats/)")
    p.add_argument("problemes", nargs="*", help="identifiants (P05, X05) ou dossiers")
    p.add_argument("--banque", help="dossier dont chaque sous-dossier avec description.md est un problème")
    p.add_argument("--essais", type=int, default=1)
    p.add_argument("--conditions", nargs="+", default=list(CONDITIONS), choices=CONDITIONS)
    p.add_argument("--paralleles", type=int, default=4)
    p.add_argument("--faute", action="store_true", help="injecter la faute connue de fautes.json (problèmes qui en ont une)")
    p.add_argument("--neutre", action="store_true", help="témoin : retour neutre à la place de l'agent")
    p.add_argument("--renoter", action="store_true", help="renoter les fiches existantes, sans appel au résolveur")
    a = p.parse_args()

    racine = os.path.join(config.RESULTATS, a.nom)
    dossiers = [trouver(x) for x in a.problemes]
    if a.banque:
        dossiers += sorted(os.path.dirname(d) for d in glob.glob(os.path.join(a.banque, "*", "description.md")))
    if a.renoter and not dossiers:
        dossiers = [os.path.join(config.REPO, d) for d in json.load(open(os.path.join(racine, "_config", "problemes.json"), encoding="utf-8"))]
    if not dossiers:
        p.error("aucun problème donné")
    conditions = tuple(c for c in CONDITIONS if c in a.conditions or c == "B")

    os.makedirs(os.path.join(racine, "fiches"), exist_ok=True)
    if not os.path.exists(os.path.join(racine, "_config")):
        shutil.copytree(os.path.join(config.ICI, "instructions"), os.path.join(racine, "_config", "instructions"))
        shutil.copy(os.path.join(config.ICI, "config.py"), os.path.join(racine, "_config"))
    connus = os.path.join(racine, "_config", "problemes.json")
    anciens = json.load(open(connus, encoding="utf-8")) if os.path.exists(connus) else []
    relatifs = {os.path.relpath(d, config.REPO).replace(os.sep, "/") for d in dossiers}
    json.dump(sorted(set(anciens) | relatifs), open(connus, "w", encoding="utf-8"), indent=1)

    if not a.renoter:
        fautes = json.load(open(config.FAUTES, encoding="utf-8")) if a.faute else {}
        if a.faute:
            dossiers = [d for d in dossiers if identifiant(d) in fautes]
        taches = [(d, e) for d in dossiers for e in range(1, a.essais + 1)]
        with ThreadPoolExecutor(a.paralleles) as ex:
            for fut in [ex.submit(un_essai, d, e, conditions, racine, fautes.get(identifiant(d)), a.neutre)
                        for d, e in taches]:
                try:
                    pid, essai, msg = fut.result()
                    print(f"{pid} essai {essai} : {msg}", flush=True)
                except Exception as e:          # un essai en échec n'arrête pas la campagne
                    print(f"ÉCHEC : {e}", flush=True)
    tous = [os.path.join(config.REPO, d) for d in json.load(open(connus, encoding="utf-8"))]
    noter_tout(racine, {identifiant(d): d for d in tous})


if __name__ == "__main__":
    sys.exit(main())
