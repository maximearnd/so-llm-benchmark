## 1. Timeline

1. **Initial decision:** Hautval chooses whether to commission the 3D seismic survey.  
   Known at this moment: prior probability good reservoir = 14/40 = 0.35, all costs, sale values, contractor track record, stimulation odds.

2. **If no survey:** Hautval chooses whether to sell the rights immediately for 120,000 EUR or drill a production well for 400,000 EUR.  
   Known: same information as above.

3. **If survey is commissioned:** Pay 95,000 EUR and observe either a favourable report or an unfavourable report.  
   Known after observation: the report and the posterior probability that the reservoir is good.

4. **After the report:** Hautval chooses whether to sell the rights at the report-dependent price or drill.  
   Known: report, posterior reservoir probability, costs, sale values.

5. **If drilling occurs:** The reservoir quality is realised as good or poor. If poor, Hautval chooses whether to attempt hydraulic stimulation for 150,000 EUR.  
   Known at the stimulation decision: the reservoir is poor, stimulation cost, 35% success probability, and payoffs.

## 2. Unknowns

- Reservoir quality: good or poor. Prior:
  \[
  P(G)=14/40=0.35,\quad P(P)=0.65.
  \]
- Survey report conditional probabilities. My reading of the track record is:
  \[
  P(F\mid G)=0.70,\qquad P(G\mid F)=0.80.
  \]
  Combining with the prior:
  \[
  P(F)=\frac{P(G)P(F\mid G)}{P(G\mid F)}
  =\frac{0.35\cdot 0.70}{0.80}=0.30625,
  \]
  \[
  P(U)=0.69375,\qquad
  P(G\mid U)=\frac{0.35-0.35\cdot0.70}{0.69375}
  =\frac{28}{185}\approx0.151351.
  \]
- Stimulation success probability: 0.35 if a poor well is stimulated.

## 3. Decision variables

- \(s\in\{0,1\}\): commission survey? Chosen initially. 1 = yes, 0 = no.
- \(d_0\in\{0,1\}\): if no survey, drill or sell? Chosen initially if \(s=0\). 1 = drill, 0 = sell.
- \(d_F\in\{0,1\}\): after favourable report, drill or sell? Chosen after observing \(F\). 1 = drill, 0 = sell.
- \(d_U\in\{0,1\}\): after unfavourable report, drill or sell? Chosen after observing \(U\). 1 = drill, 0 = sell.
- \(t\in\{0,1\}\): if a poor well has been drilled, stimulate? Chosen after learning the reservoir is poor. 1 = stimulate, 0 = do not stimulate.

## 4. Requirements

- The licence decision must be made before expiry at the end of the year. This is a firm requirement: “must decide … before the licence expires”.
- Drilling costs 400,000 EUR if drilling is chosen. This is a hard cost tied to the action.
- The survey costs 95,000 EUR if commissioned. This is a hard cost tied to the action.
- Stimulation costs 150,000 EUR if attempted. This is a hard cost tied to the action.
- Sale prices are available outside options: 120,000 EUR without survey, 300,000 EUR after favourable report, 40,000 EUR after unfavourable report.
- Reservoir quality and report accuracy are probabilistic, not constraints.
- Stimulation succeeds with probability 35%; this is probabilistic, not a constraint.
- The text asks for the “highest expected value”; this is the objective to trade off all costs and benefits.

## 5. Objective

Maximise expected final net monetary value in EUR, under risk neutrality, after all drilling, survey, stimulation, and sale consequences.

## 6. Model

Let:
\[
R_G=1{,}500{,}000-400{,}000=1{,}100{,}000.
\]
If poor and no stimulation:
\[
R_{P,0}=100{,}000-400{,}000=-300{,}000.
\]
If poor and stimulation is attempted:
\[
R_{P,1}=0.35(450{,}000)+0.65(100{,}000)-400{,}000-150{,}000=-327{,}500.
\]
Thus stimulation is not worthwhile:
\[
R_{P,1}<R_{P,0},
\]
so \(t^*=0\) and the poor-well net value is \(-300{,}000\).

For a posterior probability \(q=P(G\mid \text{information})\), the expected value of drilling is:
\[
V_D(q)=q(1{,}100{,}000)+(1-q)(-300{,}000)
=1{,}400{,}000q-300{,}000.
\]

No-survey branch:
\[
V_0=\max\{120{,}000,\;V_D(0.35)\}.
\]
\[
V_D(0.35)=0.35(1{,}100{,}000)+0.65(-300{,}000)=190{,}000.
\]
Hence if no survey, drill gives 190,000 EUR versus selling 120,000 EUR.

After a favourable report:
\[
V_F=\max\{300{,}000,\;V_D(0.80)\}.
\]
\[
V_D(0.80)=0.80(1{,}100{,}000)+0.20(-300{,}000)=820{,}000.
\]
So after \(F\), drill.

After an unfavourable report:
\[
V_U=\max\{40{,}000,\;V_D(28/185)\}.
\]
\[
V_D(28/185)
\approx -88{,}108.11.
\]
So after \(U\), sell for 40,000 EUR.

Survey value before paying survey cost:
\[
P(F)V_F+P(U)V_U
=0.30625(820{,}000)+0.69375(40{,}000)
=278{,}875.
\]
Net of survey cost:
\[
V_S=278{,}875-95{,}000=183{,}875.
\]
Compare with no survey:
\[
V_0=190{,}000>183{,}875.
\]
Therefore do not commission the survey.

## 7. Code

```python
G = 0.35
pF_G = 0.70
pG_F = 0.80

pF = (G * pF_G) / pG_F
pU = 1 - pF
pG_U = (G * (1 - pF_G)) / pU

R_G = 1_500_000 - 400_000
R_P_no = 100_000 - 400_000
R_P_stim = 0.35 * 450_000 + 0.65 * 100_000 - 400_000 - 150_000

stim = int(R_P_stim > R_P_no)
R_P = max(R_P_no, R_P_stim)

V0_drill = G * R_G + (1 - G) * R_P
V0_sell = 120_000
d0 = int(V0_drill > V0_sell)

VF_drill = pG_F * R_G + (1 - pG_F) * R_P
VF_sell = 300_000
dF = int(VF_drill > VF_sell)

VU_drill = pG_U * R_G + (1 - pG_U) * R_P
VU_sell = 40_000
dU = int(VU_drill > VU_sell)

V0 = max(V0_drill, V0_sell)
VS = -95_000 + pF * max(VF_drill, VF_sell) + pU * max(VU_drill, VU_sell)

s = int(VS > V0)
objective = max(V0, VS)

print("commission_survey =", s)
print("drill_without_survey =", d0)
print("drill_if_favourable =", dF)
print("drill_if_unfavourable =", dU)
print("stimulate_if_poor =", stim)
print("objective =", round(objective, 2), "EUR")
```

Output:

```text
commission_survey = 0
drill_without_survey = 1
drill_if_favourable = 1
drill_if_unfavourable = 0
stimulate_if_poor = 0
objective = 190000.0 EUR
```

## 8. Answer

Hautval should **not** commission the survey. Without a survey, it should **drill immediately**, with expected net value 190,000 EUR. If a favourable report were available, it should drill; after an unfavourable report, it should sell the rights. It should **not** stimulate a poor well.

```json
{
  "objective_value": 190000,
  "objective_label": "maximum expected net monetary value in EUR",
  "decision": {
    "commission_survey": 0,
    "drill_without_survey": 1,
    "drill_if_favourable": 1,
    "drill_if_unfavourable": 0,
    "stimulate_if_poor": 0
  },
  "sense": "max",
  "model_class": "finite-horizon Bayesian decision tree with expected monetary value maximization",
  "assumptions": [
    "My reading of the contractor's track record is P(favourable report | good reservoir) = 0.70 and P(good reservoir | favourable report) = 0.80, combined with the prior P(good) = 14/40.",
    "The stated well values are gross of drilling cost, so the 400,000 EUR drilling cost is subtracted whenever drilling occurs.",
    "The 150,000 EUR stimulation cost is subtracted only if stimulation is attempted, and success replaces the poor gross value of 100,000 EUR with 450,000 EUR.",
    "All decisions are evaluated by expected net monetary value because Hautval is risk neutral."
  ]
}
```