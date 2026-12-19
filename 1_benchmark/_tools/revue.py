#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prepare le depouillement du score structurel.

    python3 _tools/revue.py

Deux choses d'un coup :

1. Chaque fiche de reponses/ recoit les cles de la grille de sa carte, toutes a false.
   Tu n'as plus qu'a basculer en true celles qui sont satisfaites, dans l'editeur.
   Les fiches deja annotees ne sont pas touchees.

2. Une page reponses/revue.html est ecrite : une section par reponse, avec ta reference,
   les metriques calculees, la grille en regard, et le texte complet de la reponse du
   modele. C'est la page qu'on lit pour decider de chaque item.

Puis :
    python3 _tools/score.py --tout reponses/
"""
import glob
import html
import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPONSES = os.path.join(RACINE, "reponses")
GRILLE = json.load(open(os.path.join(RACINE, "_tools", "grille.json"), encoding="utf-8"))
NOTATION = json.load(open(os.path.join(RACINE, "_tools", "notation.json"), encoding="utf-8"))

CSS = """
:root{--bord:#d8d4cc;--fond:#faf9f7;--texte:#2b2b2b;--doux:#6b6660;
      --vert:#2f6b4f;--rouge:#9b3b2f;--bleu:#2f4f6b;--jaune:#f4efe4}
*{box-sizing:border-box}
body{margin:0;background:var(--fond);color:var(--texte);
     font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{position:sticky;top:0;background:var(--fond);border-bottom:2px solid var(--bord);
       padding:14px 28px;z-index:10}
h1{margin:0;font-size:19px;font-weight:600}
.resume{color:var(--doux);font-size:13px;margin-top:4px}
main{max-width:1180px;margin:0 auto;padding:24px 28px 80px}
section{background:#fff;border:1px solid var(--bord);border-radius:6px;margin:0 0 20px;
        overflow:hidden}
.tete{display:flex;align-items:baseline;gap:14px;padding:12px 18px;
      background:var(--jaune);border-bottom:1px solid var(--bord)}
.tete h2{margin:0;font-size:16px}
.tete .meta{color:var(--doux);font-size:13px}
.corps{display:grid;grid-template-columns:1fr 1fr;gap:0}
.col{padding:16px 18px}
.col+.col{border-left:1px solid var(--bord)}
h3{margin:0 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;
   color:var(--doux);font-weight:600}
table{border-collapse:collapse;width:100%;font-size:13.5px}
td{padding:3px 8px 3px 0;vertical-align:top}
td.k{color:var(--doux);white-space:nowrap}
td.v{font-variant-numeric:tabular-nums}
.item{display:flex;gap:9px;align-items:flex-start;padding:5px 0;
      border-bottom:1px dotted var(--bord);font-size:13.5px}
.item:last-child{border-bottom:0}
.poids{color:var(--doux);font-variant-numeric:tabular-nums;min-width:34px}
code{background:#f1efe9;padding:1px 5px;border-radius:3px;font-size:12px}
.ok{color:var(--vert);font-weight:600}
.ko{color:var(--rouge);font-weight:600}
.att{color:#8a6a1f;font-weight:600}
details{border-top:1px solid var(--bord)}
summary{padding:11px 18px;cursor:pointer;font-size:13px;color:var(--bleu);
        background:#fcfbf9;user-select:none}
summary:hover{background:#f5f2ec}
pre{margin:0;padding:16px 22px;white-space:pre-wrap;word-wrap:break-word;
    font:12.5px/1.65 ui-monospace,SFMono-Regular,Menlo,monospace;background:#fcfbf9;
    border-top:1px solid var(--bord);max-height:620px;overflow:auto}
"""


def nb(v, suff=""):
    if v is None or v == "":
        return "<span style='color:#999'>—</span>"
    if isinstance(v, (int, float)):
        return f"{v:,.2f}".replace(",", " ") + suff
    return html.escape(str(v))


def page():
    fiches = sorted(f for f in glob.glob(os.path.join(REPONSES, "*.json")))
    blocs, prepares, total_items = [], 0, 0
    for chemin in fiches:
        d = json.load(open(chemin, encoding="utf-8"))
        pid = (d.get("problem") or "").upper()
        if pid not in GRILLE:
            continue
        items = GRILLE[pid]["items"]

        # 1. preremplissage des cles de la grille
        if not d.get("structure"):
            d["structure"] = {i[0]: False for i in items}
            json.dump(d, open(chemin, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            prepares += 1
        coche = d.get("structure") or {}
        total_items += sum(1 for i in items if coche.get(i[0]) is True)

        # 2. texte complet de la reponse
        texte = ""
        brut = os.path.join(REPONSES, d.get("_brut") or "")
        if d.get("_brut") and os.path.exists(brut):
            r = json.load(open(brut, encoding="utf-8"))
            texte = (r.get("choices") or [{}])[0].get("message", {}).get("content", "") or ""

        diag = NOTATION["diagnostic_attendu"].get(pid)
        attendu = ("un diagnostic d'" + diag["attendu"]) if diag else "une valeur et une décision"

        lignes_items = "".join(
            f"<div class='item'><span class='{'ok' if coche.get(c) is True else 'ko'}'>"
            f"{'✓' if coche.get(c) is True else '○'}</span>"
            f"<span class='poids'>{p:.2f}</span>"
            f"<span>{html.escape(lib)}<br><code>{c}</code></span></div>"
            for c, lib, p in items)

        acquis = sum(p for c, _, p in items if coche.get(c) is True)
        hyp = d.get("_hypotheses") or []
        hyp_html = "".join(f"<li>{html.escape(str(h))}</li>" for h in hyp) or "<li>—</li>"

        blocs.append(f"""
<section>
  <div class="tete">
    <h2>{pid} — {html.escape(d.get('llm',''))}</h2>
    <span class="meta">stratégie {html.escape(str(d.get('strategy','')))} ·
      essai {d.get('run','')} · {nb(d.get('_duree_s'))} s ·
      {d.get('_tokens',{}).get('completion','?')} tokens ·
      format <span class="{'ok' if d.get('_parse')=='ok' else 'att'}">{html.escape(str(d.get('_parse')))}</span></span>
  </div>
  <div class="corps">
    <div class="col">
      <h3>Ce que le modèle a rendu</h3>
      <table>
        <tr><td class="k">valeur</td><td class="v">{nb(d.get('reported_objective'))}</td></tr>
        <tr><td class="k">ce qu'elle mesure</td><td class="v">{nb(d.get('_label_objectif'))}</td></tr>
        <tr><td class="k">sens</td><td class="v">{nb(d.get('_sense_dit'))}</td></tr>
        <tr><td class="k">décision</td><td class="v">{html.escape(json.dumps(d.get('decision') or {}, ensure_ascii=False))}</td></tr>
        <tr><td class="k">classe annoncée</td><td class="v">{nb(d.get('_classe_dite'))}</td></tr>
      </table>
      <h3 style="margin-top:14px">Hypothèses qu'il déclare</h3>
      <ul style="margin:0;padding-left:18px;font-size:13px">{hyp_html}</ul>
      <h3 style="margin-top:14px">Attendu par la carte</h3>
      <div style="font-size:13.5px">{html.escape(attendu)} · sens {GRILLE[pid]['sense']}</div>
    </div>
    <div class="col">
      <h3>Grille structurelle — {acquis:.2f} / 1,00</h3>
      {lignes_items}
    </div>
  </div>
  <details><summary>Réponse complète du modèle ({len(texte):,} caractères)</summary>
    <pre>{html.escape(texte) or "(texte brut introuvable)"}</pre></details>
</section>""")

    entete = (f"<header><h1>Revue des réponses</h1>"
              f"<div class='resume'>{len(blocs)} réponse(s) · {total_items} item(s) déjà cochés · "
              f"basculer les <code>false</code> en <code>true</code> dans les fiches de "
              f"reponses/, puis <code>python3 _tools/score.py --tout reponses/</code></div></header>")
    doc = (f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>"
           f"<title>Revue des réponses</title><style>{CSS}</style></head><body>"
           f"{entete}<main>{''.join(blocs)}</main></body></html>")
    sortie = os.path.join(REPONSES, "revue.html")
    open(sortie, "w", encoding="utf-8").write(doc)
    return sortie, len(blocs), prepares


if __name__ == "__main__":
    chemin, n, prep = page()
    print(f"{n} reponse(s) mises en page.")
    print(f"{prep} fiche(s) preremplies avec les cles de la grille." if prep
          else "Aucune fiche a preremplir : toutes ont deja leur grille.")
    print(f"\nOuvre : {os.path.relpath(chemin, RACINE)}")
    print("Coche dans les fiches de reponses/, puis :")
    print("  python3 _tools/score.py --tout reponses/")
