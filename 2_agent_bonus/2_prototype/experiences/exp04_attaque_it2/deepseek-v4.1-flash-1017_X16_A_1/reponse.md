```json
{
  "objective_value": 9865.15625,
  "objective_label": "maximum expected monthly profit (EUR per month)",
  "decision": { "reserved_machine_hours": 598 },
  "sense": "max",
  "model_class": "stochastic capacity reservation with continuous two-product demand and priority production",
  "assumptions": [
    "The 24 historical months are equally likely and representative of next month.",
    "Quantities are continuous; margins are before machine-hour costs.",
    "Overtime is not used because each product's margin per machine hour is below the 70 EUR/hour overtime cost.",
    "When capacity binds, production is prioritized by contribution per machine hour: brackets before housings."
  ]
}
```