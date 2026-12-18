```json
{
  "objective_value": 201000,
  "objective_label": "maximum expected net value (EUR)",
  "decision": {
    "commission_survey": 1,
    "drill_after_favourable_report": 1,
    "drill_after_unfavourable_report": 0,
    "stimulate_poor_well": 0
  },
  "sense": "max",
  "model_class": "Bayesian decision tree with expected monetary value optimization",
  "assumptions": [
    "Well values are present values before drilling and stimulation costs; stated costs are deducted when incurred.",
    "Decisions are risk neutral and maximize expected monetary value.",
    "The stimulation decision is made after a poor reservoir is revealed, and a failed stimulation leaves the well value at 100,000 EUR.",
    "Posterior probabilities after the survey are derived from the stated prior and track record using Bayes' rule."
  ]
}
```