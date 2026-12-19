Using EUR throughout.

## 1. Timeline

1. Initially, before any report, Hautval knows the prior probability of a good reservoir, all costs, sale prices, and the survey track record. It chooses whether to commission the survey.
2. If it does **not** commission the survey, it chooses either to sell the rights now for 120,000 EUR or to drill a production well.
   - If it drills, it pays 400,000 EUR and then learns whether the reservoir is good or poor.
   - If the reservoir is good, the well is worth 1,500,000 EUR gross; no stimulation option applies.
   - If the reservoir is poor, Hautval chooses whether to stimulate for 150,000 EUR, then learns whether stimulation succeeds.
3. If it **does** commission the survey, it pays 95,000 EUR and then learns whether the report is favourable or unfavourable.
   - Buyers observe the report, so the rights are worth 300,000 EUR after a favourable report and 40,000 EUR after an unfavourable report.
   - After seeing the report, Hautval chooses whether to sell the rights or drill.
   - If it drills, the same drilling and possible stimulation process as above applies, but using the posterior probability of a good reservoir conditional on the report.

## 2. Unknowns

Let \(G\) mean a good reservoir and \(B\) mean a poor reservoir.

\[
P(G)=14/40=0.35,\qquad P(B)=0.65.
\]

For the survey, let \(F\) be favourable and \(U\) unfavourable. Given:

\[
P(G\mid F)=0.7,\qquad P(F\mid G)=0.8.
\]

Using Bayes:

\[
P(F)=\frac{P(F\mid G)P(G)}{P(G\mid F)}
=\frac{0.8(0.35)}{0.7}=0.4,
\]

so

\[
P(U)=0.6.
\]

Also,

\[
P(G\mid U)=\frac{P(G)-P(G\cap F)}{P(U)}
=\frac{0.35-0.7(0.4)}{0.6}
=\frac{0.07}{0.6}
=\frac{7}{60}\approx 0.1166667.
\]

If a poor well is stimulated, success probability is 0.35 and failure probability is 0.65.

## 3. Decision variables

- \(S\in\{0,1\}\): commission survey? \(1=\) yes, \(0=\) no. Chosen initially.
- \(d_0\in\{0,1\}\): if no survey, drill? \(1=\) drill, \(0=\) sell. Chosen initially if \(S=0\).
- \(d_F\in\{0,1\}\): after favourable report, drill? \(1=\) drill, \(0=\) sell. Chosen after observing \(F\).
- \(d_U\in\{0,1\}\): after unfavourable report, drill? \(1=\) drill, \(0=\) sell. Chosen after observing \(U\).
- \(t_i\in\{0,1\}\): after drilling and finding a poor reservoir in information state \(i\), stimulate? \(1=\) yes, \(0=\) no. Chosen after learning the reservoir is poor.

## 4. Requirements

- The licence expires at year-end: “before the licence expires at the end of the year.” This is a firm timing restriction.
- Drilling costs 400,000 EUR: “Drilling a production well costs 400,000 EUR.” This is a firm cost if drilling is chosen.
- Survey costs 95,000 EUR: “commission a 3D seismic survey for 95,000 EUR.” This is a firm cost if the survey is chosen.
- Stimulation is optional and conditional on a poor well: “If a well is drilled and the reservoir turns out poor, Hautval can still try a hydraulic stimulation for 150,000 EUR.” The word “can” makes it an option to be traded off against expected cost/benefit.
- Selling and drilling are alternatives: “Instead of drilling, Hautval can sell its rights.” This is treated as a mutually exclusive choice.
- Sale prices after a report are firm market values: “after a favourable report the rights sell for 300,000 EUR, after an unfavourable one for 40,000 EUR.”
- Risk neutrality and expected value: “Hautval is risk neutral and wants the highest expected value.” This is the objective, not a constraint.

## 5. Objective

Maximise expected net present value in EUR:

\[
\text{expected revenues} - \text{expected drilling, stimulation, and survey costs}.
\]

## 6. Model

For a poor well:

- No stimulation: \(100{,}000-400{,}000=-300{,}000\) EUR.
- Stimulation: expected value
\[
0.35(450{,}000-400{,}000-150{,}000)
+0.65(100{,}000-400{,}000-150{,}000)
=-327{,}500 \text{ EUR}.
\]

Thus stimulation is not worthwhile:

\[
t^*=0.
\]

For a well drilled with probability \(p\) of being good, using \(t=0\):

\[
V_D(p)=p(1{,}500{,}000-400{,}000)
+(1-p)(100{,}000-400{,}000)
\]

\[
=p(1{,}100{,}000)+(1-p)(-300{,}000)
=1{,}400{,}000p-300{,}000.
\]

No survey:

\[
V_0=\max\{120{,}000,\;V_D(0.35)\}.
\]

\[
V_D(0.35)=1{,}400{,}000(0.35)-300{,}000=190{,}000.
\]

So without a survey, Hautval would drill with value 190,000 EUR.

With a survey:

After favourable report:

\[
V_F=\max\{300{,}000,\;V_D(0.7)\}.
\]

\[
V_D(0.7)=1{,}400{,}000(0.7)-300{,}000=680{,}000.
\]

So after \(F\), drill; value \(=680{,}000\).

After unfavourable report:

\[
V_U=\max\{40{,}000,\;V_D(7/60)\}.
\]

\[
V_D(7/60)
=1{,}400{,}000(7/60)-300{,}000
\approx -136{,}666.67.
\]

So after \(U\), sell; value \(=40{,}000\).

Expected value of conducting the survey:

\[
V_S=-95{,}000+0.4(680{,}000)+0.6(40{,}000)
\]

\[
=-95{,}000+272{,}000+24{,}000
=201{,}000.
\]

Since \(201{,}000>190{,}000\), commission the survey.

## 7. Code

```python
# Values in EUR
good_gross = 1_500_000
poor_gross = 100_000
stim_success_gross = 450_000
drill_cost = 400_000
stim_cost = 150_000
survey_cost = 95_000
sell_no_survey = 120_000
sell_F = 300_000
sell_U = 40_000
p_stim_success = 0.35

prior_good = 14 / 40
p_F_given_good = 0.8
p_good_given_F = 0.7

# Derive survey probabilities
p_F = p_F_given_good * prior_good / p_good_given_F
p_U = 1 - p_F
p_good_F = p_good_given_F
p_good_U = (prior_good - p_F * p_good_F) / p_U

def poor_state_values():
    # Does stimulation help once a poor well has already been found?
    v_no = poor_gross - drill_cost
    v_yes = (
        p_stim_success * (stim_success_gross - drill_cost - stim_cost)
        + (1 - p_stim_success) * (poor_gross - drill_cost - stim_cost)
    )
    if v_no >= v_yes:
        return 0, v_no
    else:
        return 1, v_yes

def drill_value(p_good):
    t, poor_net = poor_state_values()
    good_net = good_gross - drill_cost
    value = p_good * good_net + (1 - p_good) * poor_net
    return value, t

def best_action(p_good, sell_price):
    dv, t = drill_value(p_good)
    if dv >= sell_price:
        return 1, dv, t  # drill
    else:
        return 0, sell_price, t  # sell

# No survey
d0, v0, t0 = best_action(prior_good, sell_no_survey)

# Survey branches
dF, vF, tF = best_action(p_good_F, sell_F)
dU, vU, tU = best_action(p_good_U, sell_U)

v_survey = p_F * vF + p_U * vU - survey_cost
commission = 1 if v_survey >= v0 else 0
best_value = max(v0, v_survey)

# Optimal stimulation choice is the same in all poor-well cases here
best_stim, _ = poor_state_values()

print("commission_survey:", commission)
print("after_favourable_report_drill:", dF)
print("after_unfavourable_report_drill:", dU)
print("stimulate_poor_well:", best_stim)
print("optimal_expected_value_EUR:", best_value)
```

This prints:

```text
commission_survey: 1
after_favourable_report_drill: 1
after_unfavourable_report_drill: 0
stimulate_poor_well: 0
optimal_expected_value_EUR: 201000.0
```

## 8. Answer

Hautval should commission the survey. After a favourable report, it should drill. After an unfavourable report, it should sell the rights. If it drills and finds a poor reservoir, it should not stimulate it. The maximum expected net present value is 201,000 EUR.

```json
{
  "objective_value": 201000,
  "objective_label": "maximum expected net present value in EUR",
  "decision": {
    "commission_survey": 1,
    "after_favourable_report_drill": 1,
    "after_unfavourable_report_drill": 0,
    "stimulate_poor_well": 0
  },
  "sense": "max",
  "model_class": "Bayesian decision tree with risk-neutral expected monetary value",
  "assumptions": [
    "All stated well values are gross values before drilling and stimulation costs, and all costs are deducted when incurred.",
    "Drilling and selling the rights are mutually exclusive alternatives.",
    "Stimulation is only available after a drilled well is found to be poor.",
    "The survey cost is paid at commissioning and is separate from the post-report sale prices.",
    "If stimulation is tried, its cost is paid whether or not it succeeds."
  ]
}
```