"""Demo of the corrective agent (SO mini-challenge, bonus +5).

    streamlit run 2_agent_bonus/5_demo/app.py

The OpenRouter key comes from Streamlit secrets (online) or from the final version's usual
sources (environment variable, key file outside the repo). It is never written anywhere.
"""
import os
import sys

import streamlit as st

ICI = os.path.dirname(os.path.abspath(__file__))
for chemin in (ICI, os.path.join(os.path.dirname(ICI), "4_version_finale")):
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

try:
    if "OPENROUTER_API_KEY" in st.secrets:
        os.environ["OPENROUTER_API_KEY"] = st.secrets["OPENROUTER_API_KEY"]
except FileNotFoundError:        # no secrets file: local run, the key file is used
    pass

import config  # noqa: E402
import style   # noqa: E402

st.set_page_config(page_title="SO corrective agent", page_icon=":material/troubleshoot:", layout="wide")
style.appliquer()

pages = st.navigation([
    st.Page(os.path.join(ICI, "vues", "apercu.py"), title="Overview", icon=":material/home:", default=True),
    st.Page(os.path.join(ICI, "vues", "rejeu.py"), title="Replay a case", icon=":material/replay:"),
    st.Page(os.path.join(ICI, "vues", "direct.py"), title="Try it live", icon=":material/play_circle:"),
    st.Page(os.path.join(ICI, "vues", "resultats.py"), title="Results", icon=":material/bar_chart:"),
    st.Page(os.path.join(ICI, "vues", "methode.py"), title="How it works", icon=":material/schema:"),
])

with st.sidebar:
    st.markdown("### Corrective agent")
    st.caption("Can LLMs model decisions under uncertainty? Stochastic Optimization mini-challenge, "
               "CentraleSupélec 2026–2027. Bonus: an agent that catches and repairs the LLM's errors.")
    st.caption(f"Solver and agent: `{config.MODELE_RESOLVEUR.split('/')[-1]}` via OpenRouter.")
    st.caption("Built with Claude Code (declared use of AI).")

pages.run()
