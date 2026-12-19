```json
{
  "objective_value": 89500,
  "objective_label": "Expected value of a perfect forecast of the summer deficit, in EUR",
  "decision": {
    "rights_to_buy_in_April_thousand_m3": 500,
    "expected_cost_EUR": 237500,
    "probability_of_rationing": 0.1,
    "savings_vs_average_deficit_plan_EUR": 22000,
    "perfect_forecast_worth_EUR": 89500
  },
  "sense": "min",
  "model_class": "finite-scenario stochastic cost minimization with block purchasing and emergency truck/ration recourse",
  "assumptions": [
    "The perfect forecast is available before the April rights purchase.",
    "Unused reservoir rights have no salvage value.",
    "The average-deficit comparison plan is the deterministic optimum for the mean deficit of 370 thousand m3 under the 50-thousand-m3 block constraint, which is to buy 400 thousand m3.",
    "Costs are reported in EUR and water quantities in thousand m3."
  ]
}
```