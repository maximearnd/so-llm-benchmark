Checked: under the independent-demand reading with four equally weighted good/poor combinations, the optimum remains \(x=400\) pairs of skis and \(y=150\) snowboards, with expected profit \(140{,}375\) EUR.

```json
{
  "objective_value": 140375,
  "objective_label": "expected seasonal profit in EUR",
  "decision": { "pairs_of_skis": 400, "snowboards": 150 },
  "sense": "max",
  "model_class": "two-stage stochastic integer newsvendor problem with shared fitting capacity",
  "assumptions": [
    "I read the demand table as four equally likely good/poor combinations for skis and snowboards, each with probability 1/4.",
    "Purchased quantities are integer numbers of pairs of skis and snowboards.",
    "Items rented out earn rental revenue and are not also salvaged; only unrented items are sold at salvage value.",
    "When the 500-item fitting capacity binds, rentals are allocated to maximise profit, so snowboards are fitted before skis because their net rental-over-salvage margin is higher."
  ]
}
```