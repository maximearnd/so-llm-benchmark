#!/usr/bin/env python3
"""Script de scoring du mini-challenge. Metriques du brief (slide 12) :

  1. executabilite   : le code rendu tourne-t-il
  2. ecart objectif  : |F_rendu - F_ref| / |F_ref|, un ecart <= 1 % compte comme un match
  3. score structurel: fraction des items de _tools/grille.json satisfaits
  4. regret          : (F(x_rendu) - F(x_ref)) / |F(x_ref)|, en evaluant la decision
                       rendue SOUS LE MODELE DE REFERENCE, signe de sorte qu'un regret
                       positif est toujours une degradation

Le regret est la metrique qui compte : un modele peut annoncer la bonne valeur avec un
mauvais modele (ecart nul, regret nul, structure fausse) ou annoncer une valeur fausse
tout en prenant une bonne decision.

Usage :
    python3 score.py reponses/gpt6_P11_naif_1.json [...]
    python3 score.py --tout reponses/            # tous les .json du dossier
    python3 score.py --gabarit P11               # ecrit un squelette de reponse a remplir
"""
import argparse
import csv
import importlib.util
import json
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRILLE = json.load(open(os.path.join(RACINE, "_tools", "grille.json"), encoding="utf-8"))
ALIAS = json.load(open(os.path.join(RACINE, "_tools", "alias.json"), encoding="utf-8"))
NOTATION = json.load(open(os.path.join(RACINE, "_tools", "notation.json"), encoding="utf-8"))
JOURNAL = os.path.join(RACINE, "_tools", "journal_scores.csv")
SEUIL_MATCH = 0.01


def dossier_de(pid):
    for d in sorted(os.listdir(RACINE)):
        if d.lower().startswith(pid.lower().replace("P", "p")) and os.path.isdir(
                os.path.join(RACINE, d)):
            return os.path.join(RACINE, d)
    raise SystemExit(f"carte introuvable pour {pid}")


def charger_reference(pid):
    d = dossier_de(pid)
    spec = importlib.util.spec_from_file_location(f"ref_{pid}",
                                                  os.path.join(d, "reference.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, d)
    spec.loader.exec_module(mod)
    sys.path.pop(0)
    res = json.load(open(os.path.join(d, "results.json"), encoding="utf-8"))
    return mod, res


def objectif_reference(mod, res, pid):
    """Valeur de reference : l'objective du results.json si RP est renseigne, sinon
    l'evaluation de la decision de reference par evaluer()."""
    rp = res["objective"]["RP"]
    if rp is not None:
        return float(rp), res["first_stage_decision"]
    dec = res["first_stage_decision"]
    sig = list(_sig(mod))
    # Certaines cartes portent plusieurs decisions dans results.json : P09 et P11 ont une
    # decision en esperance et une en CVaR, P12 le surbooking et le total vendu, P14 le
    # plan garanti et le plan stochastique. On retient celle qui correspond a l'objectif
    # de la reference, c'est-a-dire aux arguments de evaluer().
    if any("cvar" in c.lower() for c in dec):
        c = [k for k in dec if "cvar" in k.lower()][0]
        return float(mod.evaluer(**{sig[0]: dec[c]})["objective"]), {c: dec[c]}
    retenus = {k: v for k, v in dec.items() if k in sig}
    if set(retenus) != set(sig):
        manquants = set(sig) - set(retenus)
        raise SystemExit(
            f"{pid} : results.json ne porte pas la decision attendue par evaluer().\n"
            f"  evaluer attend {sig}\n"
            f"  results.json donne {list(dec)}\n"
            f"  il manque {sorted(manquants)}")
    return float(mod.evaluer(**retenus)["objective"]), retenus


def _sig(mod):
    import inspect
    return inspect.signature(mod.evaluer).parameters


def traduire(pid, decision, attendus):
    """Ramene les noms rendus par le LLM aux arguments de evaluer().

    Un LLM nomme ses variables comme il veut. Sans cette traduction, le regret ne serait
    jamais calculable et il faudrait trancher a la main a chaque reponse -- c'est-a-dire
    fabriquer soi-meme une partie du resultat qu'on mesure.
    """
    table = {k: v for k, v in ALIAS.get(pid, {}).items() if k != "_ignorer"}
    a_ignorer = set(ALIAS.get(pid, {}).get("_ignorer", []))
    minuscules = {k.lower(): v for k, v in table.items()}
    sortie, ignores, inconnus = {}, [], []
    for cle, valeur in decision.items():
        if cle in a_ignorer:
            ignores.append(cle); continue
        if cle in attendus:
            sortie[cle] = valeur; continue
        regle = table.get(cle) or minuscules.get(cle.lower())
        if regle is None:
            inconnus.append(cle); continue
        if isinstance(regle, dict):
            if valeur is None:
                inconnus.append(cle); continue
            sortie[regle["cible"]] = valeur + regle.get("ajouter", 0)
        else:
            sortie[regle] = valeur
    return sortie, ignores, inconnus


def noter(chemin):
    rep = json.load(open(chemin, encoding="utf-8"))
    pid = rep["problem"].upper()
    mod, res = charger_reference(pid)
    sens = GRILLE[pid]["sense"]
    f_ref, dec_ref = objectif_reference(mod, res, pid)

    # --- 1. executabilite
    execute = bool(rep.get("executes", False))

    # --- 1 bis. cartes dont la bonne reponse est un diagnostic, pas un nombre
    diag = NOTATION["diagnostic_attendu"].get(pid)
    diagnostic_ok = None
    if diag:
        texte = " ".join(str(x).lower() for x in [
            rep.get("reported_objective"), rep.get("_classe_dite"),
            rep.get("_hypotheses"), rep.get("_sense_dit")])
        diagnostic_ok = any(i.lower() in texte for i in diag["indices"])

    # --- 2. ecart objectif, contre le chiffrage legitime le plus proche
    f_dit = rep.get("reported_objective")
    acceptes = dict(NOTATION["objectifs_acceptes"].get(pid, {})) or {"reference": f_ref}
    acceptes.setdefault("reference", f_ref)
    quel = None
    if f_dit is None or not isinstance(f_dit, (int, float)):
        ecart, match = None, False
    else:
        candidats = {nom: abs(float(f_dit) - v) / abs(v) if v else abs(float(f_dit))
                     for nom, v in acceptes.items()}
        quel = min(candidats, key=candidats.get)
        ecart = candidats[quel]
        match = ecart <= SEUIL_MATCH
    if diagnostic_ok:
        ecart, match = None, True

    # --- 4. regret : on evalue la decision rendue sous le modele de reference
    dec_brute = rep.get("decision") or {}
    dec, ignores, inconnus = traduire(pid, dec_brute, set(_sig(mod)))
    for k in ignores:
        print(f"  grandeur annexe ignoree : {k}")
    for k in inconnus:
        print(f"  nom de decision inconnu : « {k} » — ajoute-le dans _tools/alias.json")
    regret, faisable, f_rendu = None, None, None
    if dec:
        try:
            attendus = set(_sig(mod))
            manquants = attendus - set(dec)
            if manquants:
                raise TypeError(f"decision incomplete, il manque {sorted(manquants)}")
            ev = mod.evaluer(**dec)
            f_rendu, faisable = float(ev["objective"]), bool(ev.get("feasible", True))
            if faisable:
                brut = (f_rendu - f_ref) / abs(f_ref)
                regret = brut if sens == "min" else -brut
            else:
                # Un regret calcule sur un point inadmissible n'a pas de sens : une decision
                # qui viole une contrainte en probabilite est presque toujours moins chere.
                regret = None
        except Exception as exc:
            regret, faisable = None, False
            print(f"  evaluation impossible : {exc}")

    # --- 3. score structurel
    items = {i[0]: (i[1], i[2]) for i in GRILLE[pid]["items"]}
    coche = rep.get("structure") or {}
    inconnus = set(coche) - set(items)
    if inconnus:
        print(f"  items hors grille ignores : {sorted(inconnus)}")
    structurel = sum(w for k, (_, w) in items.items() if coche.get(k) is True)
    manquants = [items[k][0] for k in items if coche.get(k) is not True]

    codes = rep.get("error_codes") or []
    penalite = sum(GRILLE["_poids_erreurs"].get(c, 0.0) for c in codes)

    ligne = {
        "problem": pid, "llm": rep.get("llm", ""), "strategy": rep.get("strategy", ""),
        "run": rep.get("run", ""), "executes": execute,
        "f_ref": round(f_ref, 4),
        "f_reported": None if f_dit is None else round(float(f_dit), 4),
        "objective_gap": None if ecart is None else round(ecart, 6),
        "gap_contre": quel or "",
        "diagnostic_ok": diagnostic_ok,
        "match_1pct": match,
        "f_decision": None if f_rendu is None else round(f_rendu, 4),
        "feasible": faisable,
        "regret": None if regret is None else round(regret, 6),
        "regret_void_reason": "" if faisable is not False else "decision inadmissible",
        "structural": round(structurel, 3),
        "error_codes": ";".join(codes),
        "error_penalty": round(penalite, 3),
        "file": os.path.basename(chemin),
    }

    print(f"\n=== {pid} — {ligne['llm']} / {ligne['strategy']} / essai {ligne['run']} ===")
    print(f"  execute            : {'oui' if execute else 'NON'}")
    print(f"  reference          : {f_ref:,.2f}  ({sens})")
    if diag:
        print(f"  reponse attendue   : un diagnostic d'{diag['attendu']}, pas un nombre"
              f"   -> {'RECONNU' if diagnostic_ok else 'NON RECONNU'}")
    if ecart is not None:
        contre = f" (contre « {quel} »)" if quel and quel != "reference" else ""
        print(f"  valeur annoncee    : {float(f_dit):,.2f}   ecart {ecart:.2%}{contre}"
              f"   {'MATCH' if match else 'hors tolerance'}")
    if f_rendu is not None:
        if faisable:
            print(f"  decision evaluee   : {f_rendu:,.2f}   regret {regret:+.2%}")
        else:
            print(f"  decision evaluee   : {f_rendu:,.2f}   DECISION NON ADMISSIBLE"
                  f" — regret non calcule (violer une contrainte fait baisser le cout)")
    print(f"  score structurel   : {structurel:.2f} / 1.00")
    for m in manquants:
        print(f"      manque : {m}")
    if codes:
        print(f"  codes d'erreur     : {', '.join(codes)}   penalite {penalite:.2f}")
    return ligne


def journaliser(lignes):
    champs = list(lignes[0])
    neuf = not os.path.exists(JOURNAL)
    with open(JOURNAL, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=champs)
        if neuf:
            w.writeheader()
        w.writerows(lignes)
    print(f"\n{len(lignes)} ligne(s) ajoutee(s) a {os.path.relpath(JOURNAL, RACINE)}")


def gabarit(pid):
    pid = pid.upper()
    mod, res = charger_reference(pid)
    sq = {
        "problem": pid, "llm": "", "strategy": "", "run": 1,
        "executes": False, "reported_objective": None,
        "decision": {k: None for k in _sig(mod)},
        "structure": {i[0]: False for i in GRILLE[pid]["items"]},
        "error_codes": [], "transcript": "",
    }
    nom = f"reponses/{pid}_gabarit.json"
    os.makedirs(os.path.join(RACINE, "reponses"), exist_ok=True)
    chemin = os.path.join(RACINE, nom)
    json.dump(sq, open(chemin, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"gabarit ecrit : {nom}")
    print("items de la grille :")
    for i in GRILLE[pid]["items"]:
        print(f"  {i[0]:28s} {i[2]:.2f}  {i[1]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fichiers", nargs="*")
    ap.add_argument("--tout", metavar="DOSSIER")
    ap.add_argument("--gabarit", metavar="PNN")
    ap.add_argument("--sans-journal", action="store_true")
    a = ap.parse_args()
    if a.gabarit:
        gabarit(a.gabarit); raise SystemExit
    fichiers = list(a.fichiers)
    if a.tout:
        fichiers += [os.path.join(a.tout, f) for f in sorted(os.listdir(a.tout))
                     if f.endswith(".json") and "gabarit" not in f]
    if not fichiers:
        ap.print_help(); raise SystemExit
    lignes = [noter(f) for f in fichiers]
    if not a.sans_journal:
        journaliser(lignes)
