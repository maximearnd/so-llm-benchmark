### Corrected calculation

The contractor’s track record should be read from the wording as:

\[
P(\text{good}\mid \text{favourable})=0.70,
\qquad
P(\text{favourable}\mid \text{good})=0.80.
\]

The prior is

\[
P(G)=14/40=0.35.
\]

Then

\[
P(G\cap F)=0.35(0.80)=0.28,
\]

and since \(P(G\mid F)=0.70\),

\[
P(F)=\frac{P(G\cap F)}{P(G\mid F)}
=\frac{0.28}{0.70}=0.40.
\]

Thus

\[
P(U)=0.60,
\]

and

\[
P(G\mid U)
=\frac{P(G)-P(G\cap F)}{P(U)}
=\frac{0.35-0.28}{0.60}
=\frac{0.07}{0.60}
=\frac{7}{60}
\approx 0.1166667.
\]

For a poor well, if Hautval does not stimulate, the continuation value is 100. If it stimulates:

\[
-150+0.35(450)+0.65(100)=72.5.
\]

So Hautval should not stimulate a poor well.

Drilling value as a function of good-reservoir probability \(q\), without stimulation, is

\[
-400+1500q+100(1-q)
=-300+1400q.
\]

- Without survey:
  \[
  -300+1400(0.35)=190.
  \]
  Selling gives 120, so drill. No-survey value is 190.

- After favourable report:
  \[
  -300+1400(0.70)=680.
  \]
  Selling gives 300, so drill.

- After unfavourable report:
  \[
  -300+1400\left(\frac{7}{60}\right)
  =-136.6667.
  \]
  Selling gives 40, so sell.

Expected value with survey, after survey cost:

\[
-95+0.40(680)+0.60(40)
=-95+272+24
=201.
\]

This is greater than 190, so Hautval should commission the survey.

### Corrected Python code

```python
p0 = 14 / 40
p_good_fav = 0.70   # P(G | F)
p_fav_good = 0.80   # P(F | G)

pF = p0 * p_fav_good / p_good_fav
pU = 1.0 - pF
qF = p_good_fav
qU = p0 * (1.0 - p_fav_good) / pU

def poor_continuation(t):
    if t == 0:
        return 100.0
    return -150.0 + 0.35 * 450.0 + 0.65 * 100.0

def drilling_value(q_good, t):
    return (
        -400.0
        + q_good * 1500.0
        + (1.0 - q_good) * poor_continuation(t)
    )

t_best = 1 if poor_continuation(1) > poor_continuation(0) else 0

def drill_or_sell(drill_value, sell_value):
    if drill_value >= sell_value:
        return 1, drill_value
    return 0, sell_value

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

This gives an expected value of 201,000 EUR. The optimal policy is to commission the survey; if the report is favourable, drill; if it is unfavourable, sell; and if a drilled well is poor, do not stimulate it.

```json
{
  "objective_value": 201000,
  "objective_label": "maximum expected net present value in EUR",
  "decision": {
    "commission_survey": 1,
    "drill_if_no_survey": 1,
    "drill_after_favourable": 1,
    "drill_after_unfavourable": 0,
    "stimulate_poor_well": 0
  },
  "sense": "max",
  "model_class": "finite-horizon Bayesian decision tree with sequential binary choices",
  "assumptions": [
    "I interpret the track record as P(good|favourable)=0.70 and P(favourable|good)=0.80.",
    "The reservoir is binary: good or poor, with prior probability 0.35 of being good.",
    "Stimulation success probability 0.35 applies after a poor reservoir has been observed, and the resulting well values are as stated.",
    "All monetary figures are present values, so no additional discounting is applied.",
    "Buyers observe any filed survey report, so the stated report-contingent sale prices apply.",
    "Contingent decisions are specified for branches that may not be reached under the ex ante optimal first decision."
  ]
}
```