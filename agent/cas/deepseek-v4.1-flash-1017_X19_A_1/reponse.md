```json
{
  "objective_value": 34200,
  "objective_label": "expected total cost for Q3 in EUR",
  "decision": { "vans": 3 },
  "sense": "min",
  "model_class": "stochastic integer capacity planning",
  "assumptions": [
    "The 13-week quarter requires 3 monthly lease payments per van.",
    "Each van has weekly capacity 2 rounds/day * 5 days/week * 50 boxes/round = 500 boxes.",
    "Weekly demand scenario is fixed for all 13 weeks and vans are leased before the scenario is known.",
    "Courier capacity is 300 boxes/week and is used before any boxes are cancelled.",
    "Cancellation cost is 11 EUR per box: 9 EUR margin plus 2 EUR voucher."
  ]
}
```