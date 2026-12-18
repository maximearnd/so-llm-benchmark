The optimal March booking is 5 modules (2,500 grandstand seats), giving an expected profit of EUR 73,550. With perfect information, the scenario-specific optimal profits would average EUR 90,350, so the expected value of a perfect forecast is EUR 16,800.

```json
{
  "objective_value": 16800,
  "objective_label": "Maximum willingness to pay for a perfect demand forecast (EVPI), in EUR",
  "decision": {
    "grandstand_modules": 5,
    "perfect_forecast_value_eur": 16800
  },
  "sense": "max",
  "model_class": "Stochastic integer capacity choice with recourse overflow capacity",
  "assumptions": [
    "The EUR 30 standing-place cost applies only to places actually used and reduces the effective margin on each standing spectator to EUR 35.",
    "Unused grandstand capacity has no refund or salvage value, and all booked modules are paid for.",
    "Spectators can be served up to grandstand capacity plus 600 standing places; any excess demand is turned away.",
    "EVPI equals the expected profit when demand is known before booking minus the maximum expected profit without perfect information."
  ]
}
```