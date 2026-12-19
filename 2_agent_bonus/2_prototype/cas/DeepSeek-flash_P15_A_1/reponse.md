She should buy the full cap of **600 MWh-equivalent of rights**. Since every additional right costs 14 EUR and has expected avoided-shortfall value  
\(95 \times (0.7+0.9+1.0)/3 = 82.33\) EUR per right, the marginal benefit exceeds the cost throughout the allowed range.

At \(Q=600\):
- Dry: cost \(=14(600)+95(600-0.7\cdot600)=25{,}500\)
- Average: cost \(=14(600)+95(600-0.9\cdot600)=14{,}100\)
- Wet: cost \(=14(600)=8{,}400\)

Expected cost: \((25{,}500+14{,}100+8{,}400)/3=16{,}000\) EUR.

Knowing rainfall in advance does not change the optimal purchase: 600 rights is optimal in every state, because the cap still binds in dry and average years and is exactly needed in a wet year. Thus the value of perfect information is **0 EUR**.

```json
{
  "objective_value": 16000,
  "decision": { "rights_mwh": 600 },
  "sense": "min",
  "model_class": "stochastic expected-cost optimization",
  "assumptions": [
    "The firm contract revenue is constant and can be omitted from the optimization.",
    "Rights are paid for whether or not they convert into usable energy.",
    "The operator is risk-neutral and minimizes expected net cost.",
    "Because the rights cap equals the contract quantity and conversion never exceeds 100%, no surplus above the contract can occur.",
    "The value of perfect information is zero because the optimal rights purchase is 600 MWh in every possible rainfall state."
  ]
}
```