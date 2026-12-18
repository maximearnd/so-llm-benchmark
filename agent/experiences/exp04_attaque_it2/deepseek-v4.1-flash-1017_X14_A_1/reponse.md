```json
{
  "objective_value": 5428.888888888889,
  "objective_label": "maximum expected profit in EUR",
  "decision": {
    "hectares_sown": 77.77777777777777,
    "hectares_irrigated_if_dry_forecast": 77.77777777777777,
    "hectares_irrigated_if_wet_forecast": 0
  },
  "sense": "max",
  "model_class": "two-stage stochastic programming / Bayesian decision model",
  "assumptions": [
    "Hectares and irrigated hectares are continuous decision variables.",
    "Forecast accuracy means P(forecast dry | spring dry) = 0.8 and P(forecast wet | spring wet) = 0.8.",
    "Irrigation booked for a hectare costs 100 EUR whether the spring is wet or dry.",
    "The farmer is risk-neutral and maximizes expected profit."
  ]
}
```