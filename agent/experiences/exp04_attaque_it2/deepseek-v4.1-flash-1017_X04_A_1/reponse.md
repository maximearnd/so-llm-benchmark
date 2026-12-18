{
  "objective_value": 62091.0,
  "objective_label": "maximum expected seasonal profit in EUR",
  "decision": {
    "september_order": 1100,
    "november_order_if_oct_nov_demand_500": 200,
    "november_order_if_oct_nov_demand_300": 0
  },
  "sense": "max",
  "model_class": "finite-horizon stochastic dynamic inventory model (Markov decision process)",
  "assumptions": [
    "Orders must be nonnegative multiples of 10 jackets.",
    "Unmet demand is lost and does not return.",
    "Leftover jackets are carried forward and incur the stated storage cost at each period end.",
    "No disposal of leftover jackets is possible before the final February outlet.",
    "Probabilities for later demand are conditional on the immediately preceding realized demand as stated.",
    "The objective is expected total revenue minus purchasing costs and storage costs, plus final outlet salvage."
  ]
}