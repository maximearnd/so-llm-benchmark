```json
{
  "objective_value": 25.2,
  "decision": { "bikes_left": 28 },
  "sense": "min",
  "model_class": "Integer chance-constrained inventory/service-level optimization",
  "assumptions": [
    "The 30 recorded morning departure counts are treated as equally likely scenarios for the long-run demand distribution.",
    "A user encounters an empty rack only when departures/demand strictly exceeds the number of bikes left.",
    "The objective is to minimize daily cost at 0.90 EUR per bike left while satisfying the 10% service-level constraint.",
    "Demand is independent across days and morning returns are ignored.",
    "The 34-dock capacity is not binding."
  ]
}
```