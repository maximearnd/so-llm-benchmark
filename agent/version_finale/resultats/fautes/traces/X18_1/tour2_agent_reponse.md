The corrected reading is that skis and snowboards share the same snow state. There are only two equally shared demand scenarios: good with probability \(0.6\), and poor with probability \(0.4\).

### 1. Timeline

1. Before the season, the shop chooses \(x\) pairs of skis and \(y\) snowboards to buy. Only the probability distribution of the snow state is known.
2. During the opening weeks, the snow state is revealed and hence both ski and snowboard demand are known. The shop chooses how many skis and snowboards to fit and rent, subject to inventory, demand, and workshop capacity.
3. At the end of the season, any unrented equipment is sold for salvage.

### 2. Unknowns

\[
P(\text{good})=0.6,\qquad P(\text{poor})=0.4.
\]

| Season | Ski demand | Snowboard demand |
|---|---:|---:|
| Good | 400 | 150 |
| Poor | 250 | 90 |

Ski and snowboard demands move together because they depend on the same snow state.

### 3. Decision variables

- \(x\): integer number of ski pairs bought before the season.
- \(y\): integer number of snowboards bought before the season.
- \(r^S_s\): ski pairs rented in season state \(s\in\{\text{good},\text{poor}\}\), chosen after demand is known.
- \(r^B_s\): snowboards rented in season state \(s\), chosen after demand is known.

### 4. Requirements

- Workshop capacity: \(r^S_s+r^B_s\le 500\). This is a firm limit.
- Cannot rent more than bought: \(r^S_s\le x\), \(r^B_s\le y\).
- Cannot rent more than demand: \(r^S_s\le d^S_s\), \(r^B_s\le d^B_s\).
- Unserved customers are lost; no backlogging.
- All quantities are integer and nonnegative.
- The objective is to maximise expected profit.

### 5. Objective

Maximise expected seasonal profit in EUR:

\[
\text{expected rental revenue}
+\text{expected salvage revenue}
-\text{fleet purchase cost}.
\]

### 6. Model

Let

\[
(d^S_g,d^B_g)=(400,150),\qquad
(d^S_p,d^B_p)=(250,90),
\]

with probabilities \(0.6\) and \(0.4\).

The integer programme is

\[
\max -180x-220y
+0.6\left[520r^S_g+600r^B_g+90(x-r^S_g)+100(y-r^B_g)\right]
\]
\[
+0.4\left[520r^S_p+600r^B_p+90(x-r^S_p)+100(y-r^B_p)\right]
\]

subject to, for \(s\in\{g,p\}\),

\[
r^S_s\le x,\qquad r^S_s\le d^S_s,
\]
\[
r^B_s\le y,\qquad r^B_s\le d^B_s,
\]
\[
r^S_s+r^B_s\le 500,
\]
\[
x,y,r^S_s,r^B_s\in\mathbb Z_{\ge 0}.
\]

Equivalently,

\[
\max -90x-120y
+0.6\left(430r^S_g+500r^B_g\right)
+0.4\left(430r^S_p+500r^B_p\right),
\]

with the same constraints. Since \(500>430\), when capacity binds the shop rents snowboards before skis.

### 7. Code

```python
scenarios = {
    "good": {"prob": 0.6, "ski_demand": 400, "board_demand": 150},
    "poor": {"prob": 0.4, "ski_demand": 250, "board_demand": 90},
}

capacity = 500
ski_cost, board_cost = 180, 220
ski_rent, board_rent = 520, 600
ski_salvage, board_salvage = 90, 100

max_skis = 400
max_boards = 150

best_profit = float("-inf")
best_decision = None

for x in range(max_skis + 1):
    for y in range(max_boards + 1):
        profit = -ski_cost * x - board_cost * y

        for data in scenarios.values():
            prob = data["prob"]
            dS = data["ski_demand"]
            dB = data["board_demand"]

            # Snowboards have higher rental contribution per capacity unit,
            # so fit snowboards first if the workshop is capacity-constrained.
            rB = min(y, dB, capacity)
            rS = min(x, dS, capacity - rB)

            scenario_profit = (
                ski_rent * rS
                + board_rent * rB
                + ski_salvage * (x - rS)
                + board_salvage * (y - rB)
            )
            profit += prob * scenario_profit

        if profit > best_profit:
            best_profit = profit
            best_decision = (x, y)

print(f"Buy {best_decision[0]} pairs of skis and {best_decision[1]} snowboards.")
print(f"Expected profit: {best_profit:.2f} EUR")
```

The output is:

```text
Buy 350 pairs of skis and 150 snowboards.
Expected profit: 146800.00 EUR
```

### 8. Answer

The shop should buy **350 pairs of skis and 150 snowboards**.

The expected profit is **146,800 EUR**.

```json
{
  "objective_value": 146800,
  "objective_label": "expected seasonal profit in EUR",
  "decision": {
    "skis": 350,
    "snowboards": 150
  },
  "sense": "max",
  "model_class": "two-stage stochastic integer linear programme with common good/poor demand states",
  "assumptions": [
    "A good season occurs with probability 0.6 and a poor season with probability 0.4.",
    "Skis and snowboards share the same season state: good snow produces ski demand 400 and snowboard demand 150; poor snow produces ski demand 250 and snowboard demand 90.",
    "The snow state and demand are observed before deciding how many items to fit and rent during the opening weeks.",
    "All purchased quantities and rented quantities must be integers.",
    "Unrented equipment is sold at the end of the season for the stated salvage values.",
    "No operating or fitting costs are included beyond the stated purchase costs."
  ]
}
```