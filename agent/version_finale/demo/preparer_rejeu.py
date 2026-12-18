"""Builds the replay cases (rejeu/*.json) from campaign traces, as listed in vitrine.json.

    python demo/preparer_rejeu.py

Each case is one self-contained file: statement, every round (answer, code, output, checks,
feedback) and its evaluation against the reference. The site then needs no reference files to
replay it. Free: no solver call; at most a cached name-matching call during scoring.
"""
import json
import os

import donnees

os.makedirs(donnees.REJEU, exist_ok=True)
for c in donnees.VITRINE["cas"]:
    trace = os.path.join(donnees.config.RESULTATS, c["campagne"], "traces", c["trace"])
    if not os.path.isdir(trace):
        print(f"absent : {trace}")
        continue
    run = donnees.run_depuis_trace(trace, c["trace"].split("_")[0], c.get("correcteur", "agent"))
    run["source"] = f"Campaign `{c['campagne']}`, run {c['trace'].split('_')[1]}. Model: {donnees.config.MODELE_RESOLVEUR}."
    json.dump(run, open(os.path.join(donnees.REJEU, c["fichier"]), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False, default=str)
    etats = [m["etat"] for m in run["evaluation"].values()]
    print(f"{c['fichier']} : {len(run['tours'])} tours, {etats}")
