Using the single-winter cost model, the expected-cost optimum is 1 spare, while the 95% CVaR (worst-5% average) optimum is 2 spares.

```json
{
  "objective_value": 31500,
  "decision": {
    "average_cost_optimal_spares": 1,
    "worst_5pct_optimal_spares": 2
  },
  "sense": "min",
  "model_class": "discrete stochastic inventory/newsvendor model with expected cost and CVaR",
  "assumptions": [
    "The 18,000 EUR spare cost is charged for the winter decision under consideration, without multi-year amortization or carryover.",
    "The worst 5% objective is the 95% CVaR: the average cost of the worst 5% of winter outcomes.",
    "Each uncovered transformer failure costs 450,000 EUR; a covered failure costs only the spare already purchased.",
    "Failure distribution is for one winter: P(0)=0.85, P(1)=0.12, P(2)=0.03."
  ]
}
```