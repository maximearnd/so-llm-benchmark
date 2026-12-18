Corrected demand scenarios:

- Good season, probability \(0.6\): skis \(400\), snowboards \(150\).
- Poor season, probability \(0.4\): skis \(250\), snowboards \(90\).

Corrected Python:

```python
scenarios = [
    (0.6, 400, 150),
    (0.4, 250, 90),
]

def profit(x, y, Ds, Db):
    qb = min(y, Db, 500)
    qs = min(x, Ds, 500 - qb)
    return (
        520*qs + 600*qb
        + 90*(x - qs) + 100*(y - qb)
        - 180*x - 220*y
    )

best_value = float("-inf")
best_x = best_y = None

for x in range(0, 401):
    for y in range(0, 151):
        value = sum(p * profit(x, y, Ds, Db) for p, Ds, Db in scenarios)
        if value > best_value:
            best_value = value
            best_x, best_y = x, y

print(best_x, best_y, best_value)
```

This gives:

```text
350 150 146800.0
```

```json
{
  "objective_value": 146800,
  "objective_label": "expected seasonal profit in EUR",
  "decision": { "pairs_of_skis": 350, "snowboards": 150 },
  "sense": "max",
  "model_class": "two-stage stochastic integer program with correlated good/poor demand and shared fitting capacity",
  "assumptions": [
    "Good and poor seasons are perfectly correlated across skis and snowboards, as stated; a good season has probability 0.6.",
    "Purchased quantities are integer numbers of pairs of skis and snowboards.",
    "Only equipment that is not rented out is sold at salvage value.",
    "When the 500-item fitting capacity binds in a good season, the shop allocates capacity to maximize profit, which means fitting higher net-margin snowboards before skis."
  ]
}
```