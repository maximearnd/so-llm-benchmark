```json
{
  "objective_value": 525,
  "decision": { "spare_arms_to_order": 4 },
  "sense": "min",
  "model_class": "Discrete newsvendor expected-cost minimization",
  "assumptions": [
    "The number of broken arms is independent each season with probabilities 0.25, 0.50, 0.25 for 2, 4, 6 respectively.",
    "Each shortage arm costs 310 EUR via express courier, in addition to the cost of initially ordered arms.",
    "Each unused spare returned at season end yields a 20 EUR refund, so its net cost is 75 EUR."
  ]
}
```