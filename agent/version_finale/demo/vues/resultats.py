import altair as alt
import pandas as pd
import streamlit as st

import donnees

st.title("Results")
st.caption("Every number on this page is read from the campaign files (`resultats/<campaign>/notes.csv`), "
           "written by `campagne.py`. Each run starts from one first answer, shared by every condition, so the "
           "comparison is paired: a difference can only come from what follows that first answer.")

CONDITIONS = {"B": "B · first answer only", "C": "C · + self-critique", "agent": "Agent · + corrective feedback"}
ETATS = {"juste": "Correct", "faux": "Wrong", "inexploitable": "Unusable"}
COULEURS = alt.Scale(domain=list(ETATS.values()), range=["#46b37a", "#e5604d", "#b8bfca"])
VERDICTS = {"ameliore": "Improved", "equivalent": "Unchanged", "degrade": "Degraded", "indetermine": "Undetermined"}

campagnes = donnees.campagnes()
if not campagnes:
    st.info("No campaign yet.")
    st.stop()

for meta, lignes in campagnes:
    st.subheader(meta["titre"])
    st.markdown(meta["description"])
    neutre = meta.get("bras") == "neutre"
    df = pd.DataFrame(lignes)
    df["Condition"] = df["condition"].map({**CONDITIONS, **({"agent": "Neutral · + “check your answer”"} if neutre else {})})
    df["State"] = df["etat"].map(ETATS)
    df["Short"] = df["condition"].map({"B": "B", "C": "C", "agent": "Neutral" if meta.get("bras") == "neutre" else "Agent"})
    tableau = (df.groupby("Condition", sort=False)
               .agg(Answers=("etat", "size"),
                    Correct=("etat", lambda s: int((s == "juste").sum())),
                    Wrong=("etat", lambda s: int((s == "faux").sum())),
                    Unusable=("etat", lambda s: int((s == "inexploitable").sum())),
                    **{"Regret": ("regret", "mean")},
                    **{"Rounds": ("tours", "mean")},
                    **{"Cost": ("cout_usd", "sum")}))
    st.dataframe(tableau, width="stretch", column_config={
        "Regret": st.column_config.NumberColumn(format="percent", help="Mean regret of the decision, where computable"),
        "Rounds": st.column_config.NumberColumn(format="%.1f", help="Mean number of LLM answers per run"),
        "Cost": st.column_config.NumberColumn(format="$%.3f", help="Total real cost, solver and agent")})
    comptes = df.groupby(["Short", "State"]).size().reset_index(name="n")
    graphe = (alt.Chart(comptes).mark_bar(cornerRadius=3)
              .encode(y=alt.Y("Short:N", sort=["B", "C", "Agent", "Neutral"], title=None,
                              axis=alt.Axis(labelFontSize=13, labelFontWeight="bold", labelPadding=8)),
                      x=alt.X("n:Q", stack="zero", title="Answers", axis=alt.Axis(tickMinStep=1)),
                      color=alt.Color("State:N", scale=COULEURS, legend=alt.Legend(orient="bottom", title=None)),
                      order=alt.Order("State:N", sort="ascending"),
                      tooltip=[alt.Tooltip("Short:N", title="Condition"), "State:N", alt.Tooltip("n:Q", title="Answers")])
              .properties(height=alt.Step(34)))
    st.altair_chart(graphe, width="stretch")
    for cond in ("C", "agent"):
        paires = donnees.paires(lignes, cond)
        if paires:
            compte = pd.Series([VERDICTS[donnees.verdict(b, a)] for b, a in paires]).value_counts()
            nom = df.loc[df["condition"] == cond, "Short"].iloc[0]
            st.markdown(f"**B → {nom}**, same first answer: " + " · ".join(f"{k} **{v}**" for k, v in compte.items()))
    with st.expander("Every answer"):
        st.dataframe(df[["probleme", "essai", "Condition", "State", "regret", "tours", "cout_usd", "controles_echoues"]]
                     .rename(columns={"probleme": "Problem", "essai": "Run", "regret": "Regret", "tours": "Rounds",
                                      "cout_usd": "Cost ($)", "controles_echoues": "Failed checks"}),
                     hide_index=True, width="stretch",
                     column_config={"Regret": st.column_config.NumberColumn(format="percent")})
    st.divider()

a_venir = [c for c in donnees.VITRINE.get("a_venir", [])]
if a_venir:
    st.caption("Evaluation sets still to run with the frozen agent: " + " · ".join(a_venir) + ".")
