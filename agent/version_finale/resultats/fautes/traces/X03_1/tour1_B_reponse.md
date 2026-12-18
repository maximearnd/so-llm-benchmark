### 1. Timeline and information at each decision

1. **Before any survey or drilling**, Hautval knows:
   - the prior probability of a good reservoir: \(14/40=0.35\);
   - all costs, well values and sale values;
   - the contractor's track-record evidence;
   - the licence deadline.

   It decides whether to commission the seismic survey. Let this decision be \(s\).

2. **If \(s=1\)**, Hautval pays 95,000 EUR and then learns whether the report is favourable \(F\) or unfavourable \(U\). It knows the report, the track record, and hence the updated probability of a good reservoir. It then decides whether to drill or sell separately for each report: \(d_F\) and \(d_U\).

   **If \(s=0\)**, no new information is received. Hautval decides whether to drill or sell using the original prior: \(d_0\).

3. **If the decision is to sell**, the process ends. The sale price is:
   - 120,000 EUR without a survey;
   - 300,000 EUR after a favourable report;
   - 40,000 EUR after an unfavourable report.

4. **If the decision is to drill**, Hautval pays 400,000 EUR and then learns whether the reservoir is good or poor.

5. **If good**, the well's pre-drilling-cost value is 1,500,000 EUR and the process ends.

6. **If poor**, Hautval knows that the reservoir is poor. It decides whether to stimulate: \(t\). If it does not, the well is worth 100,000 EUR. If it does, it pays 150,000 EUR and then learns whether stimulation succeeds. Success gives 450,000 EUR; failure leaves 100,000 EUR.

### 2. Uncertain quantities

Let \(G\) mean a good reservoir and \(F\) a favourable report. The prior is

\[
P(G)=\frac{14}{40}=0.35,\qquad P(Poor)=0.65.
\]

I read the contractor's track record as

\[
P(F\mid G)=0.70,
\]
i.e. 70% of good reservoirs receive a favourable report, and

\[
P(G\mid F)=0.80,
\]
i.e. 80% of favourable reports sit on a good reservoir.

Therefore

\[
P(F)=\frac{P(G)P(F\mid G)}{P(G\mid F)}
=\frac{0.35(0.70)}{0.80}=0.30625,
\]

\[
P(U)=1-P(F)=0.69375.
\]

The posterior after a favourable report is directly

\[
P(G\mid F)=0.80.
\]

For an unfavourable report,

\[
P(G\cap U)=P(G)P(U\mid G)=0.35(1-0.70)=0.105,
\]

so

\[
P(G\mid U)=\frac{0.105}{0.69375}
=\frac{28}{185}\approx 0.151351.
\]

Stimulation success is also uncertain, with success probability 0.35, conditional on the reservoir already being known to be poor.

### 3. Decision variables

All decision variables are dimensionless and binary.

| Variable | Meaning | Domain | Chosen when |
|---|---|---:|---|
| \(s\) | Commission survey: 1 = yes, 0 = no | \(\{0,1\}\) | Before survey, knowing the prior |
| \(d_0\) | If no survey: 1 = drill, 0 = sell | \(\{0,1\}\) | If no survey, knowing the prior |
| \(d_F\) | After favourable report: 1 = drill, 0 = sell | \(\{0,1\}\) | After seeing \(F\), knowing \(P(G\mid F)\) |
| \(d_U\) | After unfavourable report: 1 = drill, 0 = sell | \(\{0,1\}\) | After seeing \(U\), knowing \(P(G\mid U)\) |
| \(t\) | Stimulate if a drilled reservoir is poor: 1 = yes, 0 = no | \(\{0,1\}\) | After drilling and observing a poor reservoir |

Once the reservoir is known to be poor, the report no longer affects the stimulation economics, so one stimulation variable is sufficient.

### 4. Requirements

- **Licence deadline — firm constraint.** “must decide what to do with them before the licence expires at the end of the year.” The decision must occur before that deadline.
- **Survey sequencing — firm if a survey is used.** “Before deciding, Hautval can commission a 3D seismic survey.” A survey, if commissioned, occurs before the drill/sell decision. It is optional, not compulsory; its 95,000 EUR cost is traded off against information value.
- **Drill versus sell exclusivity — structural requirement.** “Instead of drilling, Hautval can sell its rights.” Hautval cannot both drill and sell the same rights; the two alternatives are compared on expected value.
- **Stimulation availability — conditional and optional.** “If a well is drilled and the reservoir turns out poor, Hautval can still try a hydraulic stimulation for 150,000 EUR.” Stimulation is available only after a poor result, and its cost and expected benefit are traded off rather than mandated.
- **Information disclosure and sale prices — firm consequence of surveying.** “Survey reports are filed with the mining authority and buyers read them: after a favourable report the rights sell for 300,000 EUR, after an unfavourable one for 40,000 EUR.” If a survey is commissioned, those report-contingent prices apply.
- **Prior comparability — modelling condition.** “the company considers this site no different.” The basin frequency is applied as the prior for this site.
- **Risk attitude and objective — optimisation criterion.** “Hautval is risk neutral and wants the highest expected value.” There is no stated budget ceiling, minimum success probability or other risk constraint.

### 5. Objective

Maximise the expected net present monetary value of the chosen policy, in EUR, after subtracting all applicable costs: survey cost if commissioned, drilling cost if drilled and stimulation cost if used. This is a maximisation, not a minimisation.

### 6. Mathematical model

Work initially in thousands of EUR. If a poor well is not stimulated, its continuation value is 100. If stimulated, its expected continuation value is

\[
-150+0.35(450)+0.65(100)=72.5.
\]

Thus stimulation of a poor well has lower expected value than leaving it unstimulated:

\[
100 > 72.5.
\]

Let \(q\) be the probability of a good reservoir and let \(t\in\{0,1\}\) denote stimulation. Conditional expected value from drilling is

\[
D(q,t)=-400+1500q+(1-q)
\begin{cases}
100, & t=0,\\
72.5, & t=1.
\end{cases}
\]

Let the report probabilities and posteriors be

\[
p_F=0.30625,\quad p_U=0.69375,\quad q_F=0.80,\quad q_U=\frac{28}{185}.
\]

No-survey value:

\[
V_0(d_0,t)=d_0D(0.35,t)+(1-d_0)120.
\]

Survey value before its cost:

\[
V_S(d_F,d_U,t)=
p_F\left[d_FD(0.80,t)+(1-d_F)300\right]
+p_U\left[d_UD\!\left(\frac{28}{185},t\right)+(1-d_U)40\right],
\]

and after survey cost:

\[
V_S^{\rm net}=-95+V_S.
\]

Overall objective:

\[
\max_{s,d_0,d_F,d_U,t\in\{0,1\}}
\quad s\left(-95+V_S\right)+(1-s)V_0.
\]

The numerical comparisons are:

- Without survey:
  \[
  D(0.35,0)=-400+0.35(1500)+0.65(100)=190,
  \]
  versus sale of 120, so drilling gives 190.

- After favourable report:
  \[
  D(0.80,0)=-400+0.80(1500)+0.20(100)=820,
  \]
  versus sale of 300, so drilling gives 820.

- After unfavourable report:
  \[
  D\!\left(\frac{28}{185},0\right)
  =-400+1500\frac{28}{185}+100\frac{157}{185}
  \approx -88.108,
  \]
  versus sale of 40, so selling gives 40.

- Expected value with survey, net of its cost:
  \[
  -95+0.30625(820)+0.69375(40)
  =-95+251.125+27.75
  =183.875.
  \]

- Expected value without survey:
  \[
  190.
  \]

Since \(190>183.875\), the survey should not be commissioned. Stimulating a poor well gives 72.5 rather than 100, so it should not be stimulated.

### 7. Code

```python
p0 = 14 / 40
p_f_good = 0.70       # P(F | G)
p_good_fav = 0.80     # P(G | F)

pF = p0 * p_f_good / p_good_fav
pU = 1.0 - pF
qF = p_good_fav
qU = p0 * (1.0 - p_f_good) / pU

def poor_continuation(t):
    if t == 0:
        return 100.0
    return -150.0 + 0.35 * 450.0 + 0.65 * 100.0

def drilling_value(q_good, t):
    return (-400.0
            + q_good * 1500.0
            + (1.0 - q_good) * poor_continuation(t))

# Best stimulation choice after observing a poor well
t_best = 1 if poor_continuation(1) > poor_continuation(0) else 0

def drill_or_sell(drill_value, sell_value):
    if drill_value >= sell_value:
        return 1, drill_value       # 1 = drill
    return 0, sell_value            # 0 = sell

d0, value_no_survey = drill_or_sell(
    drilling_value(p0, t_best), 120.0
)

dF, value_F = drill_or_sell(
    drilling_value(qF, t_best), 300.0
)

dU, value_U = drill_or_sell(
    drilling_value(qU, t_best), 40.0
)

value_with_survey = -95.0 + pF * value_F + pU * value_U

if value_with_survey > value_no_survey:
    s, optimum = 1, value_with_survey
else:
    s, optimum = 0, value_no_survey

decisions = {
    "commission_survey": s,
    "drill_if_no_survey": d0,
    "drill_after_favourable": dF,
    "drill_after_unfavourable": dU,
    "stimulate_poor_well": t_best
}

print("Decision:", decisions)
print(f"Maximum expected value: {optimum * 1000:,.2f} EUR")
```

This prints an optimum of 190,000 EUR, with no survey and drilling without a survey.

### 8. Answer

Hautval should **not** commission the survey. If a survey were available:
- after a favourable report it should **drill**;
- after an unfavourable report it should **sell**.

If it drills a poor well, it should **not** stimulate it. In the actual optimal policy, Hautval skips the survey and drills under the original prior, giving an expected net value of 190,000 EUR, which exceeds the 183,875 EUR expected value obtainable by commissioning the survey.

```json
{
  "objective_value": 190000,
  "objective_label": "maximum expected net present value in EUR",
  "decision": {
    "commission_survey": 0,
    "drill_if_no_survey": 1,
    "drill_after_favourable": 1,
    "drill_after_unfavourable": 0,
    "stimulate_poor_well": 0
  },
  "sense": "max",
  "model_class": "finite-horizon Bayesian decision tree with sequential binary choices",
  "assumptions": [
    "I read the contractor track record as P(favourable|good)=0.70 and P(good|favourable)=0.80.",
    "The reservoir is binary: good or poor, with prior probability 0.35 of being good.",
    "Stimulation success probability 0.35 applies after a poor reservoir has been observed, and the resulting well values are as stated.",
    "All monetary figures are already present values, so no additional discounting is applied.",
    "Buyers observe any filed survey report, so the stated report-contingent sale prices apply.",
    "Decisions may be specified as contingent policies even for report branches not reached by the ex ante optimal choice."
  ]
}
```