import datetime
import json
import threading

import streamlit as st

import boucle
import donnees
import frise

PLAFOND_JOUR_USD = 0.50      # all visitors together, real cost
ESSAIS_PAR_SESSION = 3
ESSAIS_SIMULTANES = 2
TAILLE_MAX = 8000            # characters of a pasted statement


@st.cache_resource
def compteur():
    """Shared by every session of the server: today's spending and runs in progress."""
    return {"jour": None, "depense": 0.0, "en_cours": 0, "verrou": threading.Lock()}


def etat_du_jour():
    c = compteur()
    with c["verrou"]:
        if c["jour"] != datetime.date.today():
            c["jour"], c["depense"] = datetime.date.today(), 0.0
        return c["depense"], c["en_cours"]


st.title("Try it live")
st.caption("The loop runs now, on the problem you choose. It only receives the statement. "
           "If the problem has a reference, the answer is scored once the loop has finished.")

problemes = donnees.problemes()
fautes = donnees.fautes()
source = st.segmented_control("Problem", ["Our benchmark", "Hard problems", "Your own problem"],
                              default="Hard problems", label_visibility="collapsed") or "Hard problems"

pid, dossier, texte = None, None, ""
if source == "Your own problem":
    texte = st.text_area("Problem statement", height=260, max_chars=TAILLE_MAX,
                         placeholder="Describe a decision under uncertainty in plain words, with its data, and end "
                                     "with the question to answer.")
    pid = "USER"
else:
    prefixe = "P" if source == "Our benchmark" else "X"
    ids = [k for k in problemes if k.startswith(prefixe)]
    avec_faute = [i for i, k in enumerate(ids) if k in fautes]
    pid = st.selectbox("Problem", ids, index=avec_faute[0] if avec_faute else 0,
                       format_func=lambda k: f"{k} · {problemes[k][0]}" + ("  ·  fault available" if k in fautes else ""))
    dossier = problemes[pid][1]
    texte = donnees.enonce(dossier)
    with st.expander("Problem statement", icon=":material/description:"):
        st.markdown(texte)

with st.container(border=True):
    a, b, c = st.columns(3)
    max_corr = a.slider("Corrections at most", 1, 3, 2)
    avec_c = b.toggle("Also run self-critique (C)", help="The protocol's strategy C, on the same first answer. One more call.")
    faute = None
    if pid in fautes:
        if c.toggle("Inject a known fault", help="Shows the repair live: the solver secretly receives a modelling error."):
            faute = fautes[pid]
            st.warning(f"The solver will secretly receive, for the whole conversation: *“{faute}”*",
                       icon=":material/bug_report:")
    else:
        c.caption("No known fault for this problem.")

depense, en_cours = etat_du_jour()
faits = st.session_state.get("essais", 0)
raison = (f"Today's budget for live runs is used up (${PLAFOND_JOUR_USD:.2f}). Replays still work." if depense >= PLAFOND_JOUR_USD
          else f"You have used your {ESSAIS_PAR_SESSION} live runs for this session." if faits >= ESSAIS_PAR_SESSION
          else "Too many runs in progress, try again in a minute." if en_cours >= ESSAIS_SIMULTANES
          else "Write a problem first." if len(texte.strip()) < 80 else None)
lancer = st.button("Run the loop", type="primary", icon=":material/play_arrow:", disabled=raison is not None)
if raison:
    st.caption(raison)
else:
    st.caption(f"Usually one to three minutes. Live runs left in this session: {ESSAIS_PAR_SESSION - faits}.")

if lancer:
    st.session_state["essais"] = faits + 1
    cpt = compteur()
    with cpt["verrou"]:
        cpt["en_cours"] += 1
    etiquettes = {("resolveur", "B"): "The LLM formulates its first answer",
                  ("resolveur", "C"): "The LLM runs its self-critique (C)",
                  ("resolveur", "agent"): "The LLM corrects its answer",
                  ("correcteur", "agent"): "The corrective agent reviews the answer"}
    statut = st.status("Starting…", expanded=True)
    zone = st.container()
    vus = {"precedent": None, "rang": 0}

    def suivi(evenement, d):
        if evenement == "appel":
            statut.update(label=etiquettes[(d["role"], d["condition"])] + "…")
            statut.write(etiquettes[(d["role"], d["condition"])])
        elif evenement == "tour":
            statut.write("Code run and checks done.")
            with zone:
                if d["condition"] == "C":
                    with st.expander("Self-critique (C)", icon=":material/compare_arrows:"):
                        frise.tour(d, vus["precedent"], None, 2)
                else:
                    vus["rang"] += 1
                    frise.tour(d, vus["precedent"], None, vus["rang"])
                    vus["precedent"] = d
        elif evenement == "retour":
            with zone:
                frise.retour({"retour_agent": d["texte"]})

    try:
        res = boucle.resoudre(texte, ("B", "C", "agent") if avec_c else ("B", "agent"),
                              suivi=suivi, faute=faute, max_corrections=max_corr)
        cout = sum(t["cout_usd"] + t.get("cout_correcteur_usd", 0) for t in res["tours"])
        statut.update(label="Scoring against the reference…" if dossier else "Done", state="running")
        titre = problemes[pid][0] if dossier else "your problem"
        st.session_state["run"] = {"titre": titre, "pid": pid, "enonce": texte, "faute": faute, "correcteur": "agent",
                                   "tours": res["tours"], "evaluation": donnees.evaluer(pid, dossier, res["tours"])}
        statut.update(label=f"Done · ${cout:.3f}", state="complete", expanded=False)
        fini = True
    except Exception as e:
        cout, fini = 0.0, False
        statut.update(label="The run stopped", state="error")
        st.error(f"{e}")
    finally:
        with cpt["verrou"]:
            cpt["en_cours"] -= 1
            cpt["depense"] += cout
    if fini:
        st.rerun()

run = st.session_state.get("run")
if run and not lancer:
    st.divider()
    st.subheader("Last run" + (f" · {run['pid']}" if run["pid"] != "USER" else " · your problem"))
    frise.resume(run)
    if not run["evaluation"]:
        st.info("No reference for this problem: this is the unseen-problem case. Read the checks, the agent's "
                "feedback and what changed between rounds.", icon=":material/visibility:")
    frise.entete(run)
    frise.frise(run)
    st.download_button("Download the full trace (JSON)", json.dumps(run, indent=2, ensure_ascii=False, default=str),
                       file_name=f"trace_{run['pid']}.json", mime="application/json", icon=":material/download:")
