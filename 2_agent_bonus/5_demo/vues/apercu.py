import streamlit as st

import donnees
import style

st.title("Can an agent repair an LLM's stochastic-programming mistakes?")
st.markdown("An LLM writes a stochastic program for a decision problem stated in plain words. Our agent runs its code, "
            "checks the answer against our error taxonomy, and sends back targeted feedback, quoting the problem, "
            "until there is nothing left to fix. **The loop only ever sees the problem statement**: the reference "
            "solution is used afterwards, to score.")

style.boucle()

k = donnees.chiffres_cles()
cartes = []
if "agent" in k:
    cartes.append((f"{k['agent'][0]} / {k['agent'][1]}", "Injected faults repaired by the agent",
                   "A known modelling error, imposed on the solver by a hidden instruction it keeps.", "bon"))
if "neutre" in k:
    cartes.append((f"{k['neutre'][0]} / {k['neutre'][1]}", "…by a neutral “check your answer”",
                   "Control arm: same faults, same loop, nothing specific said.", "neutre"))
cartes.append((f"{k.get('degradees', 0)} / {k.get('justes', 0)}", "Correct answers broken",
               "Correct before the loop, wrong after it.", "bon" if not k.get("degradees") else ""))
if "cout_moyen" in k:
    cartes.append((f"${k['cout_moyen']:.3f}", "Average cost of a corrected run",
                   f"Real cost, solver and agent together; {k['tours_moyens']:.1f} LLM rounds on average.", ""))
style.chiffres(cartes)

st.subheader("Three ways in")
a, b, d = st.columns(3)
with a.container(border=True, height="stretch"):
    st.markdown("**Replay a case**  \nRecorded runs, step by step: an injected fault found and fixed, the same fault "
                "under a neutral feedback, a correct answer left alone. Instant, free.")
    st.page_link("vues/rejeu.py", label="Replay a case", icon=":material/replay:")
with b.container(border=True, height="stretch"):
    st.markdown("**Try it live**  \nPick one of our problems, or paste your own. Watch the loop run on a problem "
                "it has never seen. One to three minutes.")
    st.page_link("vues/direct.py", label="Try it live", icon=":material/play_circle:")
with d.container(border=True, height="stretch"):
    st.markdown("**See the numbers**  \nPaired comparisons: the same first answer, then nothing, the protocol's "
                "self-critique, or the agent.")
    st.page_link("vues/resultats.py", label="Results", icon=":material/bar_chart:")
