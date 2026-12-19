import os

import streamlit as st

import config

st.title("How it works")

st.subheader("The loop")
st.markdown("""
1. **The LLM formulates.** It receives the benchmark's structured prompt (strategy B), byte for byte: timeline,
   unknowns, variables, requirements, objective, model, Python code, and a final JSON block.
2. **Its code runs**, in a separate Python process with a time limit, with no access to any key.
3. **Automatic SO checks** read the answer and the code's output. They are deterministic and free.
4. **The corrective agent** (an LLM with a fixed instruction) reads the problem, the answer and the check results.
   It raises at most four modelling errors it is sure of, each backed by a quote of the problem, and never gives a
   number. If it finds nothing, it answers “nothing to fix” and the loop stops.
5. Otherwise its feedback goes back to the LLM, in the same conversation, for at most
   """ + str(config.MAX_CORRECTIONS) + """ corrections.
""")

st.subheader("What is checked, and by whom")
st.markdown("""
| Code | Taxonomy (brief, slide 13) | What is looked for | Caught by |
|---|---|---|---|
| FORMAT | Answer format | Final JSON block present, with objective, decision and sense | Check |
| EXEC | Code execution | The code runs to the end | Check |
| E10 | Model–code mismatch | The reported value is one the code prints | Check + agent (point 9) |
| E8 | Constraint omitted or invented | Every question of the text has its own answer; no requirement missing or invented | Check + agent (7, 11) |
| E1 | Mean-value substitution | An uncertain quantity replaced by its average | Agent (1) |
| E2 / E4 | Missing recourse / wrong stage | A corrective action missing, or placed at the wrong moment | Agent (3) |
| E3 | Non-anticipativity violation | A decision taken before the uncertainty that depends on the outcome | Agent (2) |
| E5 | Scenario weighting | Probabilities that differ from the text or do not sum to 1 | Agent (4) |
| E6 | Chance constraint mishandled | A firm requirement priced as a cost, or a reliability level used the wrong way | Agent (5) |
| E7 | Risk-measure error | Tail risk computed on the wrong side or at the wrong level | Agent (6) |
| E9 | Objective error | Not what the text asks to optimise, or the wrong direction | Agent (8) |
| E11 | Data or units error | Numbers or units that differ from the text | Agent (10) |
| E12 | Firm statement relaxed (ours) | An assumption that bends a “must”; an impossible plan not diagnosed as such | Agent (12) |
""")
st.caption("Numbers in brackets refer to the points of the agent's instruction, shown verbatim at the bottom of this page.")

st.subheader("Watertightness")
st.markdown("""
The loop (`boucle.py`) and everything it imports receive **only the problem statement**. They never open a
reference, a results file, a grid or an alias table. Scoring is done afterwards by `notation.py`, which the loop
does not import. On this site, the score badge appears once the loop has finished.
""")

st.subheader("Measuring what the agent adds")
st.markdown("""
- **Paired conditions.** One first answer per run, then: nothing (B), the protocol's self-critique (C), or the
  agent. The difference is what the follow-up brings, not the randomness of a new first answer.
- **Injected faults.** The solver model is right on almost all our problems, so natural errors are too rare to
  measure the agent's recall. We impose a known modelling error through a hidden instruction kept for the whole
  conversation, as a model that believes its reading would. The agent never sees it.
- **Control arm.** The same faults under a neutral “check your answer”. If that repaired them too, the agent's
  content would not matter.
""")

st.subheader("Limits")
st.markdown("""
- The agent checks the modelling, not the arithmetic: a wrong number from a right model is caught only when the
  code and the reported value disagree (E10).
- The LLM's code is executed on the server, in a throwaway container, with a time limit and no key in its
  environment. This is not a full sandbox.
- Live runs on this site are capped per session and per day.
""")

with st.expander("The corrective agent's instruction, verbatim", icon=":material/description:"):
    st.code(open(config.INSTRUCTIONS_CORRECTEUR, encoding="utf-8").read(), language="markdown")
st.caption(f"Models: solver `{config.MODELE_RESOLVEUR}`, agent `{config.MODELE_CORRECTEUR}` "
           f"(reasoning effort {config.EFFORT_CORRECTEUR}). Code: `2_agent_bonus/4_version_finale/` in the project repository.")
