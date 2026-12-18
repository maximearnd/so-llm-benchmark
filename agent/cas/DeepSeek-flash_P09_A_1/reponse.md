```json
{
  "objective_value": 2124000,
  "decision": { "forward_blocks": 18 },
  "sense": "min",
  "model_class": "5% worst-tail CVaR cost minimization with integer forward hedging",
  "assumptions": [
    "Quarterly demand is exactly 18 GWh.",
    "Forward purchases are limited to between 0 and 18 blocks of 1 GWh.",
    "No transaction costs or other constraints apply.",
    "The 5% worst outcomes are represented by the 340 EUR/MWh scenario, which has probability 0.05.",
    "objective_value is total quarterly cost in EUR; this equals 118 EUR/MWh when all 18 GWh are hedged."
  ]
}
```