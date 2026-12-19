Optimal expected profit calculations:
- Buy 350 pairs of skis and 150 snowboards.
- Good season: all 500 items rented; profit = \(350(520)+150(600)-350(180)-150(220)=176{,}000\) EUR.
- Poor season: rent 250 skis and 90 snowboards, salvage 100 skis and 60 snowboards; profit = \(103{,}000\) EUR.
- Expected profit = \(0.6(176{,}000)+0.4(103{,}000)=146{,}800\) EUR.

```json
{
  "objective_value": 146800,
  "objective_label": "maximum expected seasonal profit in EUR",
  "decision": {
    "pairs_of_skis": 350,
    "snowboards": 150
  },
  "sense": "max",
  "model_class": "two-stage stochastic optimization with correlated demand scenarios and a shared workshop-capacity constraint",
  "assumptions": [
    "Equipment quantities are integer pairs/items.",
    "The 500-item fitting limit applies separately in each realized season scenario.",
    "Unrented equipment can always be sold at the stated salvage prices.",
    "If demand exceeds available equipment or workshop capacity, the shop serves the most profitable items first.",
    "The only relevant scenarios are the stated good and poor seasons with probabilities 0.6 and 0.4."
  ]
}
```