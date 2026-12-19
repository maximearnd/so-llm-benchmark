```json
{
  "objective_value": 474400,
  "objective_label": "minimum expected total cost (EUR)",
  "decision": {
    "Nordbach": 6,
    "Sudrain": 10
  },
  "sense": "min",
  "model_class": "chance-constrained integer stochastic programming",
  "assumptions": [
    "Generators must be purchased in whole units.",
    "Rental cost is linear per missing generator per season.",
    "The 90% reliability condition applies to the probability of meeting both districts' needs simultaneously with purchased generators."
  ]
}
```