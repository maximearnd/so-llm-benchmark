1. **Timeline**
   - **Initially**, before any survey: choose whether to commission the seismic survey. Known: prior reservoir probability, costs, sale prices, and survey price.
   - If the survey is commissioned, pay **95,000 EUR** and observe a **favourable** or **unfavourable** report.
   - **After a report**, if a survey was done: choose **sell the rights** or **drill**. Known: the report, the posterior probability of a good reservoir, the relevant sale price, drilling cost, and possible stimulation value.
   - If no survey is commissioned, choose **sell immediately** or **drill immediately**.
   - If a well is drilled, pay **400,000 EUR** and learn whether the reservoir is good or poor.
   - If the reservoir is **poor**, choose whether to **stimulate** for **150,000 EUR**. Known: poor reservoir outcome, stimulation success probability, and values.
   - Payoffs are realised.

2. **Unknowns**
   - Reservoir quality is uncertain. Prior:  
     \[
     P(G)=14/40=0.35.
     \]
   - I read the contractor's record as:
     \[
     P(F\mid G)=0.70,\qquad P(G\mid F)=0.80.
     \]
     Then
     \[
     P(G\cap F)=0.35(0.70)=0.245,
     \]
     \[
     P(F)=\frac{P(G\cap F)}{P(G\mid F)}=\frac{0.245}{0.80}=0.30625.
     \]
     Thus
     \[
     P(G\mid F)=0.80,
     \]
     and
     \[
     P(G\mid U)=\frac{P(G)-P(G\cap F)}{1-P(F)}
     =\frac{0.35-0.245}{0.69375}
     =\frac{28}{185}\approx 0.151351.
     \]
   - Stimulation success is Bernoulli with probability \(0.35\).

3. **Decision variables**
   - \(s\in\{0,1\}\): commission survey, chosen initially. \(1=\) yes, \(0=\) no.
   - \(d_0\in\{0,1\}\): drill without survey, chosen if no survey is done. \(1=\) drill, \(0=\) sell.
   - \(d_F\in\{0,1\}\): drill after favourable report. \(1=\) drill, \(0=\) sell.
   - \(d_U\in\{0,1\}\): drill after unfavourable report. \(1=\) drill, \(0=\) sell.
   - \(\sigma\in\{0,1\}\): stimulate a poor well. \(1=\) yes, \(0=\) no.

4. **Requirements**
   - The deadline is firm: “before the licence expires at the end of the year.”
   - Survey cost is is to be traded off against expected value: “commission a 3D seismic survey for 95,000 EUR.”
   - Drilling cost is a trade-off: “Drilling a production well costs 400,000 EUR.”
   - Stimulation cost is a trade-off: “try a hydraulic stimulation for 150,000 EUR.”
   - Sale prices are taken as given market values: “the rights sell for 120,000 EUR”; “after a favourable report the rights sell for 300,000 EUR, after an unfavourable one for 40,000 EUR.”
   - Report outcomes and reservoir outcomes are exogenous probabilities: “The report is either favourable or unfavourable”; “35% of cases.”
   - Objective is expected monetary value: “risk neutral and wants the highest expected value.”

5. **Objective**
   Maximise expected net monetary value in EUR, after all survey, drilling, stimulation, and sale cash flows. Direction: **maximise**.

6. **Model**
   Work in thousands of EUR. Let
   \[
   R_G=1500-400=1100,\qquad R_P=100-400=-300.
   \]
   If a poor well is stimulated, the expected incremental value is
   \[
   \Delta=0.35(450-100)-150=122.5-150=-27.5<0.
   \]
   Therefore \(\sigma=0\): do not stimulate a poor well. Thus poor-well payoff remains \(-300\).

   Drill values:
   \[
   D_0=0.35(1100)+0.65(-300)=190.
   \]
   \[
   D_F=0.80(1100)+0.20(-300)=820.
   \]
   \[
   D_U=\frac{28}{185}(1100)+\frac{157}{185}(-300)\approx -88.108.
   \]

   Without survey:
   \[
   V_0=\max\{120,D_0\}=\max\{120,190\}=190.
   \]
   So \(d_0=1\).

   With survey:
   - After favourable: \(\max\{300,D_F\}=\max\{300,820\}=820\), so \(d_F=1\).
   - After unfavourable: \(\max\{40,D_U\}=\max\{40,-88.108\}=40\), so \(d_U=0\).
   \[
   V_s=-95+P(F)(820)+P(U)(40)
   =-95+0.30625(820)+0.69375(40)
   =183.875.
   \]
   Since \(183.875<190\), do not commission the survey: \(s=0\).

7. **Code**
```python
pG = 14/40
pF_given_G = 0.70       # P(F | G)
pG_given_F = 0.80       # P(G | F)

pG_and_F = pG * pF_given_G
pF = pG_and_F / pG_given_F
pU = 1 - pF
pG_given_U = (pG - pG_and_F) / pU

drill_cost = 400_000
stim_cost = 150_000
stim_success = 0.35

good_value = 1_500_000
poor_value = 100_000
stim_success_value = 450_000

sell_no_survey = 120_000
sell_F = 300_000
sell_U = 40_000
survey_cost = 95_000

poor_no_stim = poor_value - drill_cost
poor_stim = (stim_success * stim_success_value
             + (1 - stim_success) * poor_value
             - drill_cost - stim_cost)

stimulate = 1 if poor_stim > poor_no_stim else 0
poor_payoff = max(poor_no_stim, poor_stim)

def drill_ev(p_good):
    return p_good * (good_value - drill_cost) + (1 - p_good) * poor_payoff

D0 = drill_ev(pG)
DF = drill_ev(pG_given_F)
DU = drill_ev(pG_given_U)

d0 = 1 if D0 >= sell_no_survey else 0
dF = 1 if DF >= sell_F else 0
dU = 1 if DU >= sell_U else 0

value_no_survey = max(sell_no_survey, D0)
value_F = max(sell_F, DF)
value_U = max(sell_U, DU)
value_survey = -survey_cost + pF * value_F + pU * value_U

commission = 1 if value_survey > value_no_survey else 0
objective = max(value_no_survey, value_survey)

print("commission_survey =", commission)
print("drill_without_survey =", d0)
print("drill_after_favourable =", dF)
print("drill_after_unfavourable =", dU)
print("stimulate_poor_well =", stimulate)
print("objective_value_EUR =", objective)
```

8. **Answer**
   Do **not** commission the survey. Without a survey, drill immediately. If a favourable report were somehow available, drill. If an unfavourable report were available, sell. Do not stimulate a poor well. The optimal expected net value is **190,000 EUR**.

```json
{
  "objective_value": 190000,
  "objective_label": "maximum expected net value in EUR",
  "decision": {
    "commission_survey": 0,
    "drill_without_survey": 1,
    "drill_after_favourable_report": 1,
    "drill_after_unfavourable_report": 0,
    "stimulate_poor_well": 0
  },
  "sense": "max",
  "model_class": "finite-horizon Bayesian decision tree with binary decisions and expected monetary value maximization",
  "assumptions": [
    "I read the contractor's track record as P(F|G)=0.70 and P(G|F)=0.80.",
    "The prior probability of a good reservoir is 14/40=0.35.",
    "Hautval is risk neutral and maximizes expected monetary value.",
    "The sale prices after a report apply if Hautval sells the rights after commissioning the survey.",
    "Stimulation is decided after observing a poor reservoir and is independent of the earlier decisions.",
    "No taxes, financing costs, or additional discounting beyond the stated present values are included."
  ]
}
```