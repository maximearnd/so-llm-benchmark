```json
{
  "objective_value": 1934.1666666667,
  "objective_label": "maximum expected profit per game (EUR)",
  "decision": { "portions_to_cook": 330 },
  "sense": "max",
  "model_class": "Single-period newsvendor model using the empirical distribution of reconstructed demand",
  "assumptions": [
    "Demand for the next game is equally likely to match each of the 12 reconstructed demand scenarios.",
    "On sold-out games, actual demand equals portions cooked plus the queue count recorded at sellout.",
    "Unsold portions have zero salvage value.",
    "Each portion costs 4 EUR to prepare and sells for 11 EUR.",
    "Portions must be cooked in multiples of 10."
  ]
}
```