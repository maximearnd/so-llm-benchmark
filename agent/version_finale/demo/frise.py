"""The round-by-round timeline: the one display component, shared by Replay and Live."""
import re

import pandas as pd
import streamlit as st

import config

CONTROLES = {
    "json_present": ("Final JSON block", "FORMAT"),
    "code_present": ("Code provided", "FORMAT"),
    "code_tourne": ("Code runs", "EXEC"),
    "valeur_annoncee_imprimee": ("Reported value is what the code prints", "E10"),
    "questions_toutes_repondues": ("Every question is answered", "E8"),
}
ETATS = {"juste": ("Correct", "green", ":material/check_circle:"),
         "faux": ("Wrong", "red", ":material/cancel:"),
         "inexploitable": ("Unusable", "gray", ":material/help:")}


def latex(texte):
    r"""LLMs write \( \) and \[ \]; Streamlit's markdown renders $ and $$."""
    texte = re.sub(r"\\\[(.+?)\\\]", lambda m: f"$${m.group(1)}$$", texte, flags=re.S)
    return re.sub(r"\\\((.+?)\\\)", lambda m: f"${m.group(1).strip()}$", texte, flags=re.S)


def _plat(dec, prefixe=""):
    sortie = {}
    for k, v in (dec or {}).items():
        sortie.update(_plat(v, f"{prefixe}{k} / ") if isinstance(v, dict) else {f"{prefixe}{k}": v})
    return sortie


def _nombre(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.4g}"


def badge_etat(metriques, avec_regret=True):
    """Badge of a round's evaluation against the reference."""
    if not metriques:
        return
    texte, couleur, icone = ETATS.get(metriques["etat"], ("Unscored", "gray", ":material/help:"))
    regret = metriques.get("regret")
    if avec_regret and regret is not None and metriques["etat"] != "inexploitable":
        texte += f" · regret {regret:.1%}"
    st.badge(texte, color=couleur, icon=icone)


def _decision(tour, precedent):
    js = tour.get("json") or {}
    avant = _plat((precedent.get("json") or {}).get("decision")) if precedent else {}
    lignes = [{"Decision": k, "Value": _nombre(v),
               "Before": _nombre(avant[k]) if k in avant else "",
               "_change": bool(precedent) and (k not in avant or avant[k] != v)}
              for k, v in _plat(js.get("decision")).items()]
    if not lignes:
        st.caption("No decision in the final JSON block." if js else "No final JSON block.")
    else:
        df = pd.DataFrame(lignes)
        colonnes = ["Decision", "Value"] + (["Before"] if precedent else [])
        style = df[colonnes].style.apply(
            lambda ligne: ["background-color: rgba(255, 196, 0, .25); font-weight: 600"
                           if df.loc[ligne.name, "_change"] else "" for _ in ligne], axis=1)
        st.dataframe(style, hide_index=True, width="stretch")
    if "objective_value" in js:
        st.markdown(f"**Reported objective:** {_nombre(js['objective_value'])}"
                    + (f"  \n<span style='color:gray'>{js.get('objective_label', '')}</span>" if js.get("objective_label") else ""),
                    unsafe_allow_html=True)
    if js.get("model_class"):
        st.caption(f"Model class (in its words): {js['model_class']}")


def _controles(tour):
    for c in tour.get("controles", []):
        if c["ok"] is None:
            continue
        nom, code = CONTROLES.get(c["nom"], (c["nom"], c["code"]))
        icone = ":material/check_circle:" if c["ok"] else ":material/error:"
        couleur = "green" if c["ok"] else "red"
        st.markdown(f":{couleur}[{icone}] **{nom}** <span style='color:gray;font-size:.8em'>{code}</span>",
                    unsafe_allow_html=True, help=c["preuve"])
        if not c["ok"]:
            st.caption(c["preuve"])


def tour(t, precedent=None, metriques=None, rang=1):
    """One round: the LLM's answer, its decision, the checks, the code."""
    with st.container(border=True):
        haut, droite = st.columns([3, 2], vertical_alignment="center")
        titre = ("First answer" if rang == 1 else "Answer after feedback") if t["condition"] != "C" else "Answer after self-critique"
        haut.markdown(f"##### Round {rang} · {titre}")
        with droite:
            badge_etat(metriques)
        gauche, milieu = st.columns([3, 2], gap="medium")
        with gauche:
            _decision(t, precedent)
        with milieu:
            st.markdown("**Automatic SO checks**")
            _controles(t)
        notes = []
        if t.get("json_herite"):
            notes.append("no new JSON block: the previous answer stands")
        if t.get("code_herite"):
            notes.append("no new code: the previous code stands")
        if notes:
            st.caption(" · ".join(notes).capitalize() + ".")
        a, b = st.columns(2)
        with a.expander("Code and its output", icon=":material/code:"):
            if t.get("code"):
                st.code(t["code"], language="python", line_numbers=True)
                ex = t.get("execution") or {}
                st.markdown("**Output**")
                st.code((ex.get("stdout") or "") + (ex.get("stderr") or "") or "(nothing printed)", language="text")
            else:
                st.caption("No code.")
        with b.expander("Full answer", icon=":material/article:"):
            st.markdown(latex(t["texte"]))
        st.caption(f"Cost of this round: ${t.get('cout_usd', 0):.4f}")


def retour(t, correcteur="agent"):
    """The feedback written after a round, or the stop."""
    texte = t.get("retour_agent")
    if texte is None:
        return
    neutre = correcteur == "neutre"
    with st.chat_message("assistant", avatar=":material/campaign:" if neutre else ":material/troubleshoot:"):
        if config.MARQUEUR_RIEN in texte:
            st.markdown("**Corrective agent:** nothing to fix. The loop stops here.")
        else:
            st.markdown("**Neutral feedback (control arm)**" if neutre else "**Corrective agent:** feedback sent back to the LLM")
            st.markdown(latex(texte))
        if t.get("cout_correcteur_usd"):
            st.caption(f"Cost of the review: ${t['cout_correcteur_usd']:.4f}")


def etapes(run):
    """The story in order: [("tour", t, previous), ("retour", t, None), ...] along the B → agent path."""
    chemin = [t for t in run["tours"] if t["condition"] != "C"]
    sortie, precedent = [], None
    for t in chemin:
        sortie.append(("tour", t, precedent))
        if t.get("retour_agent") is not None:
            sortie.append(("retour", t, None))
        precedent = t
    return sortie


def resume(run):
    """Before → after, in one line of metrics."""
    chemin = [t for t in run["tours"] if t["condition"] != "C"]
    ev = run.get("evaluation") or {}
    premier, dernier = chemin[0], chemin[-1]
    c = st.columns([3, 3, 2, 2])
    with c[0]:
        st.caption("First answer")
        badge_etat(ev.get(f"{premier['condition']}{premier['numero']}")) if ev else st.markdown("—")
    with c[1]:
        st.caption("Final answer")
        badge_etat(ev.get(f"{dernier['condition']}{dernier['numero']}")) if ev else st.markdown("—")
    c[2].metric("LLM rounds", len(chemin))
    cout = sum(t.get("cout_usd", 0) + t.get("cout_correcteur_usd", 0) for t in chemin)
    c[3].metric("Cost", f"${cout:.3f}")


def frise(run, jusqua=None):
    """The whole timeline, optionally cut after `jusqua` steps (replay step by step)."""
    ev = run.get("evaluation") or {}
    rang = 0
    for i, (genre, t, precedent) in enumerate(etapes(run)):
        if jusqua is not None and i >= jusqua:
            break
        if genre == "tour":
            rang += 1
            tour(t, precedent, ev.get(f"{t['condition']}{t['numero']}"), rang)
        else:
            retour(t, run.get("correcteur", "agent"))
    if jusqua is None or jusqua >= len(etapes(run)):
        c = [t for t in run["tours"] if t["condition"] == "C"]
        if c:
            with st.expander("Comparison: the same first answer, followed by the protocol's self-critique (strategy C)",
                             icon=":material/compare_arrows:"):
                tour(c[0], run["tours"][0], ev.get(f"C{c[0]['numero']}"), 2)


def entete(run):
    """Problem statement and, if any, the injected fault."""
    if run.get("faute"):
        st.warning(f"**Injected fault.** The solver secretly received this instruction, and kept it for the whole "
                   f"conversation: *“{run['faute']}”*  \nThe corrective agent never sees it. It only sees a wrong answer.",
                   icon=":material/bug_report:")
    with st.expander(f"Problem statement · {run['pid']} {run['titre']}", icon=":material/description:"):
        st.markdown(run["enonce"])
