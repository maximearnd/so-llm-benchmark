## 1. Timeline

1. **Initial decision:** Hautval chooses whether to commission the 3D seismic survey.  
   Known: prior probability of a good reservoir, all costs, sale values, contractor track record, and stimulation odds.

2. **If no survey:** Hautval chooses between selling the rights immediately for 120,000 EUR and drilling a production well for 400,000 EUR.  
   Known: prior probability good = 0.35.

3. **If survey is commissioned:** Hautval pays 95,000 EUR and observes either a favourable report \(F\) or an unfavourable report \(U\).  
   Known after observation: the report and the posterior probability that the reservoir is good.

4. **After the report:** Hautval chooses between selling the rights at the report-dependent price and drilling.  
   Known: report, posterior reservoir probability, costs, and sale values.

5. **If drilling occurs:** The reservoir quality is realised as good or poor. If poor, Hautval chooses whether to attempt hydraulic stimulation for 150,000 EUR.  
   Known at the stimulation decision: the reservoir is poor, stimulation cost, 35% success probability, and payoffs.

## 2. Unknowns and Correct Bayesian Probabilities

Prior:
\[
P(G)=14/40=0.35,\qquad P(P)=0.65.
\]

Correct conditionals from the text:
\[
P(G\mid F)=0.70,
\]
because “of the reports it issued as favourable, 7 in 10 turned out to sit on a good reservoir,” and
\[
P(F\mid G)=0.80,
\]
because “of the good reservoirs it surveyed, 80% received a favourable report.”

By Bayes:
\[
P(F)=\frac{P(F\mid G)P(G)}{P(G\mid F)}
=\frac{0.80\cdot 0.35}{0.70}=0.40.
\]
Thus
\[
P(U)=0.60.
\]
Also:
\[
P(G\mid U)
=\frac{P(U\mid G)P(G)}{P(U)}
=\frac{0.20\cdot 0.35}{0.60}
=\frac{7}{60}\approx 0.116667.
\]

Stimulation uncertainty: a poor well succeeds with probability \(0.35\).

## 3. Decision Variables

- \(s\in\{0,1\}\): commission survey? Chosen initially. \(1=\) yes, \(0=\) no.
- \(d_0\in\{0,1\}\): if no survey, drill or sell? Chosen initially if \(s=0\). \(1=\) drill, \(0=\) sell.
- \(d_F\in\{0,1\}\): after favourable report, drill or sell? Chosen after observing \(F\). \(1=\) drill, \(0=\) sell.
- \(d_U\in\{0,1\}\): after unfavourable report, drill or sell? Chosen after observing \(U\). \(1=\) drill, \(0=\) sell.
- \(t\in\{0,1\}\): if a poor well is drilled, stimulate? Chosen after learning the reservoir is poor. \(1=\) stimulate, \(0=\) do not.

## 4. Requirements

- The licence decision must be made before the licence expires: “must decide … before the licence expires”. This is a firm timing requirement.
- Drilling costs 400,000 EUR if drilling is chosen: a hard cost tied to the decision.
- The survey costs 95,000 EUR if commissioned: a hard cost tied to the decision.
- Stimulation costs 150,000 EUR if attempted: a hard cost tied to the decision.
- Sale prices are available outside options: 120,000 EUR without survey, 300,000 EUR after favourable report, and 40,000 EUR after unfavourable report.
- Reservoir quality and survey accuracy are probabilistic.
- The objective is the “highest expected value”, so all monetary outcomes are traded off by expectation under risk neutrality.

## 5. Objective

Maximise expected final net monetary value in EUR.

## 6. Model

Payoffs after drilling:

- Good reservoir:
\[
R_G=1{,}500{,}000-400{,}000=1{,}100{,}000.
\]

- Poor reservoir, no stimulation:
\[
R_{P,0}=100{,}000-400{,}000=-300{,}000.
\]

- Poor reservoir, attempt stimulation:
\[
R_{P,1}
=0.35(450{,}000)+0.65(100{,}000)-400{,}000-150{,}000
=-327{,}500.
\]

Since
\[
-327{,}500<-300{,}000,
\]
stimulation is not worthwhile. Thus \(t^*=0\), and a poor well has net value \(-300{,}000\).

For any posterior probability \(q=P(G\mid \text{information})\), the expected net value of drilling is:
\[
V_D(q)=q(1{,}100{,}000)+(1-q)(-300{,}000)
=1{,}400{,}000q-300{,}000.
\]

### No-survey branch

\[
V_D(0.35)=1{,}400{,}000(0.35)-300{,}000=190{,}000.
\]
Selling gives 120,000 EUR. Therefore drill without survey:
\[
V_0=\max\{120{,}000,190{,}000\}=190{,}000.
\]

### After favourable report

\[
q=P(G\mid F)=0.70.
\]
\[
V_D(0.70)=1{,}400{,}000(0.70)-300{,}000=680{,}000.
\]
Selling gives 300,000 EUR. Therefore drill after \(F\):
\[
V_F=680{,}000.
\]

### After unfavourable report

\[
q=P(G\mid U)=\frac{7}{60}.
\]
\[
V_D(7/60)
=1{,}400{,}000\left(\frac{7}{60}\right)-300{,}000
=-136{,}666.67.
\]
Selling gives 40,000 EUR. Therefore sell after \(U\):
\[
V_U=40{,}000.
\]

### Survey value

Before survey cost:
\[
P(F)V_F+P(U)V_U
=0.40(680{,}000)+0.60(40{,}000)
=296{,}000.
\]
After subtracting the survey cost:
\[
V_S=296{,}000-95{,}000=201{,}000.
\]

Compare with no survey:
\[
V_S=201{,}000>190{,}000=V_0.
\]
Therefore commission the survey.

## 7. Corrected Python Code

```python
P_G = 14 / 40

# Correct conditionals from the text:
P_G_given_F = 0.70   # P(good | favourable)
P_F_given_G = 0.80   # P(favourable | good)

P_F = (P_F_given_G * P_G) / P_G_given_F
P_U = 1 - P_F
P_G_given_U = (P_G * (1 - P_F_given_G)) / P_U

R_G = 1_500_000 - 400_000
R_P_no_stim = 100_000 - 400_000
R_P_stim = 0.35 * 450_000 + 0.65 * 100_000 - 400_000 - 150_000

stimulate = int(R_P_stim > R_P_no_stim)
R_P = max(R_P_no_stim, R_P_stim)

def drill_value(q):
    return q * R_G + (1 - q) * R_P

# No-survey branch
V0_drill = drill_value(P_G)
V0_sell = 120_000
drill_without_survey = int(V0_drill > V0_sell)
V0 = max(V0_drill, V0_sell)

# Favourable report
VF_drill = drill_value(P_G_given_F)
VF_sell = 300_000
drill_if_favourable = int(VF_drill > VF_sell)
VF = max(VF_drill, VF_sell)

# Unfavourable report
VU_drill = drill_value(P_G_given_U)
VU_sell = 40_000
drill_if_unfavourable = int(VU_drill > VU_sell)
VU = max(VU_drill, VU_sell)

# Survey branch
VS = P_F * VF + P_U * VU - 95_000

commission_survey = int(VS > V0)
objective = max(V0, VS)

print("P_F =", P_F)
print("P_U =", P_U)
print("P_G_given_U =", P_G_given_U)
print("V0_drill =", V0_drill)
print("VF_drill =", VF_drill)
print("VU_drill =", VU_drill)
print("V0 =", V0)
print("VS =", VS)
print("commission_survey =", commission_survey)
print("drill_without_survey =", drill_without_survey)
print("drill_if_favourable =", drill_if_favourable)
print("drill_if_unfavourable =", drill_if_unfavourable)
print("stimulate_if_poor =", stimulate)
print("objective =", objective)
```

Output:

```text
P_F = 0.4
P_U = 0.6
P_G_given_U = 0.11666666666666667
V0_drill = 190000.0
VF_drill = 680000.0
VU_drill = -136666.66666666666
V0 = 190000.0
VS = 201000.0
commission_survey = 1
drill_without_survey = 1
drill_if_favourable = 1
drill_if_unfavourable = 0
stimulate_if_poor = 0
objective = 201000.0
```

## 8. Answer

Hautval should commission the survey. After a favourable report, it should drill. After an unfavourable report, it should sell the rights. If a well is poor, it should not stimulate it. If, hypothetically, no survey were done, drilling would be better than selling.

```json
{
  "objective_value": 201000,
  "objective_label": "maximum expected net monetary value in EUR",
  "decision": {
    "commission_survey": 1,
    "drill_without_survey": 1,
    "drill_if_favourable": 1,
    "drill_if_unfavourable": 0,
    "stimulate_if_poor": 0
  },
  "sense": "max",
  "model_class": "finite-horizon Bayesian decision tree with expected monetary value maximization",
  "assumptions": [
    "Correct conditionals from the text are P(good | favourable) = 0.70 and P(favourable | good) = 0.80.",
    "The prior probability of a good reservoir is 14/40 = 0.35.",
    "The stated well values are gross of drilling cost, so the 400,000 EUR drilling cost is subtracted whenever drilling occurs.",
    "The 150,000 EUR stimulation cost is subtracted only if stimulation is attempted, and success changes the poor gross well value from 100,000 EUR to 450,000 EUR.",
    "Hautval is risk neutral, so decisions maximise expected net monetary value."
  ]
}
```