import streamlit as st

import donnees
import frise

st.title("Replay a case")
st.caption("Recorded runs of the final version, shown exactly as they happened. Nothing is called: instant and free.")

cas = donnees.cas_rejeu()
if not cas:
    st.info("No replay case yet. Run `python demo/preparer_rejeu.py`.")
    st.stop()

noms = [c["titre_cas"] for c in cas]
choix = st.pills("Case", noms, default=noms[0], label_visibility="collapsed") or noms[0]
run = cas[noms.index(choix)]

with st.container(border=True):
    st.markdown(f"**What to look at.** {run['histoire']}")
    st.caption(run.get("source", ""))

frise.resume(run)
frise.entete(run)

n = len(frise.etapes(run))
pas = st.toggle("Step by step", help="Show the run one step at a time, as in a presentation.")
jusqua = st.slider("Steps shown", 1, n, 1) if pas and n > 1 else None
frise.frise(run, jusqua)
