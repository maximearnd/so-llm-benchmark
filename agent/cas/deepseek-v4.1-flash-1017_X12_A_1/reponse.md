{
  "objective_value": 191333.3333333333,
  "objective_label": "minimum expected total cost for the quarter (EUR)",
  "decision": {
    "permanent_agents_now": 18,
    "temporary_agents_after_flop": 0,
    "temporary_agents_after_moderate": 0,
    "temporary_agents_after_hit": 10
  },
  "sense": "min",
  "model_class": "two-stage stochastic integer optimization (newsvendor with recourse)",
  "assumptions": [
    "Each permanent or temporary agent can handle up to 2,000 calls per quarter.",
    "Temporary agents can be chosen after observing the launch outcome, up to 10.",
    "Unanswered calls cost 9 EUR each; outcome probabilities are as stated.",
    "Decision variables must be integer numbers of agents."
  ]
}