Correction: the counted customer levels are all multiples of 5, so demand in bottles is deterministic for each customer count:
\[
D = \frac45 N \cdot 1 + \frac15 N \cdot 2 = \frac65 N.
\]
There is no additional binomial purchase randomness.

Corrected code:

```python
probs = {
    250: 0.10,
    300: 0.20,
    350: 0.25,
    400: 0.20,
    450: 0.15,
    500: 0.10,
}

best_cases = None
best_profit = -float("inf")

for cases in range(0, 61):
    Q = 12 * cases
    case_cost = 96 if cases < 40 else 84
    purchase_cost = cases * case_cost
    expected_profit = 0.0

    for customers, p in probs.items():
        demand = 6 * customers // 5  # exact bottles demanded
        sold = min(Q, demand)
        leftover = max(Q - demand, 0)
        shortage = max(demand - Q, 0)

        profit = (
            15 * sold
            - purchase_cost
            - 1 * leftover
            - 2 * shortage
        )
        expected_profit += p * profit

    if expected_profit > best_profit:
        best_profit = expected_profit
        best_cases = cases

print(best_cases, best_profit)
# 40 2886.0
```

```json
{
  "objective_value": 2886,
  "objective_label": "expected seasonal profit (EUR)",
  "decision": { "cases": 40 },
  "sense": "max",
  "model_class": "single-period discrete newsvendor with all-units quantity discount and deterministic demand given customer count",
  "assumptions": [
    "Exactly 4/5 of counted customers buy one bottle and 1/5 buy two bottles, with no additional purchase randomness.",
    "The kiosk orders once before the season and has no replenishment.",
    "Unsold bottles are collected/destroyed at 1 EUR per bottle, and each unmet bottle demand costs 2 EUR in goodwill."
  ]
}
```