{
  "objective_value": 550,
  "objective_label": "maximum expected annual profit in thousands of EUR (EUR 550,000)",
  "decision": { "A": 2, "B": 2 },
  "sense": "max",
  "model_class": "integer linear program with a 90% expected-shortfall (CVaR) risk constraint",
  "assumptions": [
    "A and B are nonnegative whole-number contract counts not exceeding 20 each.",
    "The average loss over the worst 10% of years is interpreted as 90% CVaR/expected shortfall, allowing partial probability mass within the crossing scenario.",
    "Profits are in thousands of EUR, and the loss limit of 1.5 million EUR equals 1500 in those units."
  ]
}