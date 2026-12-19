#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lance tous les prompts de la banque sur les trois modeles du brief, via OpenRouter.

   export OPENROUTER_API_KEY="sk-or-..."
   python3 _tools/run_llm.py

C'est tout. Le script trouve lui-meme les identifiants des modeles chez OpenRouter, puis
fait le tour des quinze cartes en strategie naive et structuree, pour les trois modeles.

Protocole (_tools/prompts.md) : une conversation neuve par essai, aucun historique,
temperature par defaut -- le parametre n'est jamais envoye.

Chaque appel ecrit trois fichiers :
   reponses/brut/<modele>_<PNN>_<strat>_<essai>.json   la reponse API complete
   reponses/code/<modele>_<PNN>_<strat>_<essai>.py     le code rendu, s'il y en a
   reponses/<modele>_<PNN>_<strat>_<essai>.json        la fiche lue par score.py

Dans la fiche, `executes`, `structure` et `error_codes` restent vides : ce sont les trois
champs qui demandent ton jugement. Le script ne les devine pas et n'execute jamais le code
rendu par un modele.

Reprise : une fiche deja presente est sautee. Relancer apres une coupure, ou apres avoir
ajoute un essai, ne refait que ce qui manque.
"""

# ==========================================================================
#  REGLAGES  --  en temps normal, il n'y a rien a changer ici.
# ==========================================================================

# Cle API. Laisse vide et exporte OPENROUTER_API_KEY dans ton shell :
#     export OPENROUTER_API_KEY="sk-or-..."
# Si tu la colles ici, retire-la avant de mettre ce fichier dans le paquet rendu.
CLE_API = ""

# Les trois modeles imposes par le brief, et ce qu'il faut chercher dans le catalogue
# OpenRouter pour chacun. Le script resout tout seul l'identifiant exact au demarrage et
# affiche ce qu'il a retenu. Si un nom change chez OpenRouter, corrige le motif ici.
# PROVISOIRE, 18/12/2026 : le compte OpenRouter est rattache a une organisation dont la
# liste blanche de modeles ne laisse passer que DeepSeek flash. En attendant l'acces aux
# deux autres, on fait tourner la banque sur ce seul modele. Les trois lignes du brief sont
# conservees en commentaire : les remettre des que l'acces est ouvert.
RECHERCHE = {
    "DeepSeek-flash":  ["deepseek-v4.1-flash-1017"],
    # "GPT-6":           ["gpt-6"],
    # "Gemini-3.1-Pro":  ["gemini-3.1-pro", "gemini-3.1"],
    # "DeepSeek-V4-Pro": ["deepseek-v4-pro", "deepseek-v4"],
}

# Pour forcer un identifiant a la main, mets-le ici ; sinon laisse vide.
#     MODELES = {"GPT-6": "openai/gpt-6"}
MODELES = {}

# Options propres a un modele. Le brief demande DeepSeek avec le raisonnement active.
# Le brief demande DeepSeek-V4-Pro avec le raisonnement active. Rien n'est active pour le
# modele flash : ce n'est pas le modele du brief, et forcer une option qu'il ne gere pas
# ferait echouer l'appel.
OPTIONS = {
    # "DeepSeek-V4-Pro": {"reasoning": {"enabled": True}},
}

# Cartes a traiter. Liste vide = les quinze.
#     exemple : PROBLEMES = ["P04", "P07", "P11", "P13", "P14"]
PROBLEMES = []

# Strategies : "A" naive, "B" structuree.
STRATEGIES = ["A", "B"]

# Repetitions. Le brief en demande trois sur au moins cinq cartes : pour cela, relance le
# script avec ESSAIS = 3 et PROBLEMES limite a ces cinq cartes. Les essais deja faits sont
# sautes, seuls les nouveaux partent.
ESSAIS = 1

# Secondes d'attente entre deux appels.
PAUSE = 2.0

# Secondes sans aucune donnee recue avant d'abandonner une lecture et de retenter.
# Les reponses tres longues (la P05 depasse 30 000 tokens) peuvent etre lentes.
DELAI_LECTURE = 600

# Nombre de tentatives par appel, attente doublante entre chaque.
ESSAIS_RESEAU = 4

# Mets True pour voir ce qui partirait sans rien envoyer ni rien depenser.
A_BLANC = False

# Secondes de repit avant le premier appel, pour pouvoir arreter par Ctrl-C apres avoir lu
# les identifiants retenus et le nombre d'appels.
REPIT = 6

# ==========================================================================
#  Au-dela, il n'y a plus rien a regler.
# ==========================================================================

import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS = os.path.join(RACINE, "prompts")
REPONSES = os.path.join(RACINE, "reponses")
JOURNAL = os.path.join(RACINE, "_tools", "journal_appels.csv")
API = "https://openrouter.ai/api/v1"
FICHIERS = {"A": "A_naif", "B": "B_structure"}


def cle():
    k = (CLE_API or os.environ.get("OPENROUTER_API_KEY", "")).strip()
    if not k:
        sys.exit("Pas de cle API.\n"
                 '  export OPENROUTER_API_KEY="sk-or-..."\n'
                 "  ou remplis CLE_API en tete de ce fichier.")
    return k


def appel_api(chemin, charge=None, methode="GET", essais=ESSAIS_RESEAU):
    url = f"{API}{chemin}"
    donnees = json.dumps(charge).encode() if charge is not None else None
    entetes = {"Authorization": f"Bearer {cle()}",
               "Content-Type": "application/json",
               "X-Title": "Mini-challenge SO - banque de problemes"}
    attente = 4
    for tentative in range(1, essais + 1):
        req = urllib.request.Request(url, data=donnees, headers=entetes, method=methode)
        try:
            with urllib.request.urlopen(req, timeout=DELAI_LECTURE) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            corps = e.read().decode(errors="replace")[:400]
            if e.code in (429, 500, 502, 503, 504) and tentative < essais:
                print(f"    HTTP {e.code} — nouvelle tentative dans {attente}s")
                time.sleep(attente); attente *= 2; continue
            raise RuntimeError(f"HTTP {e.code} sur {chemin}\n{corps}")
        except urllib.error.URLError as e:
            if tentative < essais:
                print(f"    reseau injoignable ({e.reason}) — reprise dans {attente}s")
                time.sleep(attente); attente *= 2; continue
            raise RuntimeError(f"reseau injoignable : {e.reason}")
        except (TimeoutError, OSError) as e:
            # lecture expiree ou connexion coupee en cours de reponse : frequent sur les
            # reponses tres longues. On retente, l'appel precedent n'a rien ecrit.
            if tentative < essais:
                print(f"    lecture interrompue ({type(e).__name__}) — reprise dans {attente}s")
                time.sleep(attente); attente *= 2; continue
            raise RuntimeError(f"lecture interrompue : {type(e).__name__} {e}")


def resoudre():
    """Trouve l'identifiant OpenRouter de chaque modele a partir des motifs de RECHERCHE."""
    catalogue = [m.get("id", "") for m in appel_api("/models").get("data", [])]
    resolus, soucis = {}, []
    for nom, motifs in RECHERCHE.items():
        if MODELES.get(nom):
            resolus[nom] = MODELES[nom]
            print(f"  {nom:17s} -> {MODELES[nom]}   (force a la main)")
            continue
        trouves = []
        for motif in motifs:
            trouves = [i for i in catalogue if motif.lower() in i.lower()]
            if trouves:
                break
        if not trouves:
            soucis.append(nom)
            print(f"  {nom:17s} -> AUCUN modele ne correspond a {motifs}")
            continue
        # on prefere l'identifiant le plus simple : pas de variante gratuite, pas de
        # suffixe de date ou de taille, et a defaut le plus court.
        def rang(i):
            return (":free" in i, "-mini" in i or "-nano" in i or "-lite" in i,
                    bool(re.search(r"-\d{4}", i)), len(i))
        trouves.sort(key=rang)
        resolus[nom] = trouves[0]
        autres = ", ".join(trouves[1:4])
        print(f"  {nom:17s} -> {trouves[0]}"
              + (f"\n  {'':17s}    autres candidats : {autres}" if autres else ""))
    if soucis:
        sys.exit(f"\nIdentifiant introuvable pour : {', '.join(soucis)}.\n"
                 "Corrige le motif dans RECHERCHE, ou mets l'identifiant exact dans MODELES.")
    return resolus


def extraire_bloc_json(texte):
    blocs = re.findall(r"```json\s*(.*?)```", texte, re.S)
    if not blocs:
        blocs = re.findall(r"```\s*(\{.*?\})\s*```", texte, re.S)
    if not blocs:
        return None, "aucun bloc json en fin de reponse"
    try:
        return json.loads(blocs[-1].strip()), None
    except json.JSONDecodeError as e:
        return None, f"bloc json illisible : {e}"


def extraire_code(texte):
    blocs = re.findall(r"```(?:python|py)\s*(.*?)```", texte, re.S)
    return "\n\n# --- bloc suivant ---\n\n".join(b.strip() for b in blocs) if blocs else None


def journaliser(ligne):
    neuf = not os.path.exists(JOURNAL)
    with open(JOURNAL, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ligne))
        if neuf:
            w.writeheader()
        w.writerow(ligne)


def un_appel(nom, slug, options, pid, strat, essai, blanc):
    base = f"{nom}_{pid}_{strat}_{essai}"
    fiche = os.path.join(REPONSES, base + ".json")
    if os.path.exists(fiche):
        print(f"  {base} — deja fait")
        return False
    prompt = open(os.path.join(PROMPTS, f"{pid}_{FICHIERS[strat]}.txt"),
                  encoding="utf-8").read()
    if blanc:
        print(f"  {base} — {slug}, {len(prompt)} caracteres")
        return False

    charge = {"model": slug, "messages": [{"role": "user", "content": prompt}]}
    charge.update(options or {})
    t0 = time.time()
    rep = appel_api("/chat/completions", charge, "POST")
    duree = round(time.time() - t0, 1)

    os.makedirs(os.path.join(REPONSES, "brut"), exist_ok=True)
    json.dump(rep, open(os.path.join(REPONSES, "brut", base + ".json"), "w",
                        encoding="utf-8"), indent=2, ensure_ascii=False)

    texte = (rep.get("choices") or [{}])[0].get("message", {}).get("content", "") or ""
    bloc, err = extraire_bloc_json(texte)
    code = extraire_code(texte)
    if code:
        os.makedirs(os.path.join(REPONSES, "code"), exist_ok=True)
        open(os.path.join(REPONSES, "code", base + ".py"), "w", encoding="utf-8").write(
            f"# Code rendu par {nom} sur {pid}, strategie {strat}, essai {essai}.\n"
            f"# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.\n\n"
            + code + "\n")

    usage = rep.get("usage") or {}
    json.dump({
        "problem": pid, "llm": nom, "strategy": strat, "run": essai,
        "executes": None,
        "reported_objective": (bloc or {}).get("objective_value"),
        "decision": (bloc or {}).get("decision") or {},
        "structure": {}, "error_codes": [],
        "_model_slug": rep.get("model", slug),
        "_sense_dit": (bloc or {}).get("sense"),
        "_classe_dite": (bloc or {}).get("model_class"),
        "_label_objectif": (bloc or {}).get("objective_label"),
        "_hypotheses": (bloc or {}).get("assumptions"),
        "_parse": err or "ok", "_duree_s": duree,
        "_tokens": {"prompt": usage.get("prompt_tokens"),
                    "completion": usage.get("completion_tokens")},
        "_brut": f"brut/{base}.json",
        "_code": f"code/{base}.py" if code else None,
    }, open(fiche, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    journaliser({"horodatage": time.strftime("%Y-%m-%dT%H:%M:%S"), "modele": nom,
                 "slug": rep.get("model", slug), "probleme": pid, "strategie": strat,
                 "essai": essai, "duree_s": duree,
                 "tokens_prompt": usage.get("prompt_tokens"),
                 "tokens_sortie": usage.get("completion_tokens"),
                 "parse": err or "ok", "fichier": base + ".json"})
    print(f"  {base} — {duree}s, {usage.get('completion_tokens', '?')} tokens de sortie, "
          f"{'OK' if not err else 'ATTENTION : ' + err}")
    return True


def main():
    for s in STRATEGIES:
        if s not in FICHIERS:
            sys.exit(f'Strategie inconnue : « {s} ». Attendu "A" ou "B".')
    cartes = PROBLEMES or sorted({f[:3] for f in os.listdir(PROMPTS) if f.endswith(".txt")})
    for pid in cartes:
        for s in STRATEGIES:
            p = os.path.join(PROMPTS, f"{pid}_{FICHIERS[s]}.txt")
            if not os.path.exists(p):
                sys.exit(f"Prompt introuvable : {os.path.relpath(p, RACINE)}")

    print("Identification des modeles chez OpenRouter :")
    modeles = resoudre()

    os.makedirs(REPONSES, exist_ok=True)
    prevus = [(nom, pid, s, e) for nom in modeles for pid in cartes
              for s in STRATEGIES for e in range(1, ESSAIS + 1)]
    restants = [t for t in prevus
                if not os.path.exists(os.path.join(
                    REPONSES, f"{t[0]}_{t[1]}_{t[2]}_{t[3]}.json"))]
    print(f"\n{len(prevus)} appel(s) au programme : {len(modeles)} modele(s) "
          f"x {len(cartes)} carte(s) x {len(STRATEGIES)} strategie(s) x {ESSAIS} essai(s)")
    print(f"{len(prevus) - len(restants)} deja fait(s), {len(restants)} a faire."
          + ("   [A BLANC : rien ne part]" if A_BLANC else ""))
    if not restants:
        print("\nRien a faire. Pour ajouter des repetitions, augmente ESSAIS.")
        return
    if not A_BLANC and REPIT > 0:
        print(f"\nDemarrage dans {REPIT} secondes. Ctrl-C pour arreter.")
        try:
            time.sleep(REPIT)
        except KeyboardInterrupt:
            print("\nArrete avant le premier appel."); return
        print()

    faits, rates = 0, []
    try:
        for nom, slug in modeles.items():
            print(f"--- {nom}  ({slug}) ---")
            for pid in cartes:
                for strat in STRATEGIES:
                    for essai in range(1, ESSAIS + 1):
                        try:
                            if un_appel(nom, slug, OPTIONS.get(nom, {}), pid, strat,
                                        essai, A_BLANC):
                                faits += 1
                                time.sleep(PAUSE)
                        except RuntimeError as e:
                            # on note et on continue : rien n'a ete ecrit pour cet appel,
                            # une relance du script le reprendra.
                            rates.append(f"{nom}_{pid}_{strat}_{essai}")
                            print(f"  {nom}_{pid}_{strat}_{essai} — ECHEC : "
                                  f"{str(e)[:120]}")
                            time.sleep(PAUSE)
            print()
    except KeyboardInterrupt:
        print(f"\n\nInterrompu. {faits} appel(s) faits et conserves ; "
              "relancer reprend ou ca s'est arrete.")
        return

    if rates:
        print(f"{len(rates)} appel(s) en echec, a reprendre en relancant le script :")
        for r in rates:
            print(f"    {r}")
        print()
    if not A_BLANC:
        print(f"{faits} appel(s) effectue(s). Fiches dans reponses/.")
        print("Remplis `executes`, `structure` et `error_codes` a la main "
              "(grille : _tools/grille_notation.md), puis :")
        print("  python3 _tools/score.py --tout reponses/")


main()
