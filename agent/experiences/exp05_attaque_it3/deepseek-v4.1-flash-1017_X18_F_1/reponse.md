### 1. Timeline

1. **Before the season starts:** The shop knows purchase costs, rental revenues, salvage values, workshop capacity, and the possible demand outcomes. It chooses how many pairs of skis \(x\) and how many snowboards \(y\) to buy.
2. **During the opening weeks of the season:** Demand is realised. The shop learns how many skis and snowboards are demanded in that season, then decides how many of the available items to fit/rent, subject to the 500-item fitting capacity. Customers who cannot be fitted are lost.
3. **At the end of the season:** Any purchased equipment that was not rented out is sold to the second-hand dealer for salvage value.

### 2. Unknowns

The uncertain quantities are:

- ski demand: \(D_s \in \{400,250\}\);
- snowboard demand: \(D_b \in \{150,90\}\).

I read the demand table as giving four equally likely combinations of good/poor demand for the two products:

\[
(400,150),\quad (400,90),\quad (250,150),\quad (250,90),
\]

each with probability \(1/4\).

### 3. Decision variables

- \(x\): number of pairs of skis bought before the season. Units: pairs of skis. Domain: nonnegative integer. Chosen before demand is known.
- \(y\): number of snowboards bought before the season. Units: snowboards. Domain: nonnegative integer. Chosen before demand is known.
- \(s_k\): number of pairs of skis actually rented in demand scenario \(k\). Units: pairs. Domain: nonnegative integer. Chosen after demand in scenario \(k\) is known.
- \(b_k\): number of snowboards actually rented in demand scenario \(k\). Units: snowboards. Domain: nonnegative integer. Chosen after demand in scenario \(k\) is known.

### 4. Requirements

- \(x,y \ge 0\), integer. Firm modelling requirement.
- In each scenario, cannot rent more than bought:
  \[
  s_k \le x,\qquad b_k \le y.
  \]
  Firm: “the shop buys its rental fleet” before renting.
- In each scenario, cannot rent more than demand:
  \[
  s_k \le D^s_k,\qquad b_k \le D^b_k.
  \]
  Firm: “A customer whose equipment cannot be fitted is not served.”
- Workshop fitting capacity:
  \[
  s_k+b_k \le 500.
  \]
  Firm: “The workshop can fit at most 500 items.”
- Unrented equipment is salvaged:
  skis at 90 EUR/pair and snowboards at 100 EUR/board. This is a revenue in the objective, not a constraint.
- The shop maximises expected seasonal profit. Trade-off: all costs and revenues are balanced through the objective.

### 5. Objective

Maximise expected seasonal profit, where profit equals:

\[
\text{rental revenue}+\text{salvage revenue}-\text{purchase cost}.
\]

### 6. Model

Let scenarios be indexed by \(k\in\{GG,GP,PG,PP\}\), each with probability \(1/4\). Let \(D^s_k,D^b_k\) be the corresponding ski and snowboard demands.

Maximise

\[
\frac14\sum_k \left[
520s_k+600b_k+90(x-s_k)+100(y-b_k)-180x-220y
\right]
\]

subject to

\[
0\le s_k\le x,\qquad
0\le b_k\le y,
\]

\[
s_k\le D^s_k,\qquad
b_k\le D^b_k,
\]

\[
s_k+b_k\le 500,
\]

\[
x,y,s_k,b_k\in\mathbb Z_+.
\]

Equivalently, because only net margins matter once purchases are made:

\[
\frac14\sum_k \left[430s_k+500b_k\right]-90x-120y.
\]

When capacity binds, snowboards are fitted first because their net rental-over-salvage margin is 500 EUR, versus 430 EUR for skis.

### 7. Code

```python
cost_s, cost_b = 180, 220
rev_s, rev_b = 520, 600
sal_s, sal_b = 90, 100
capacity = 500

# Equally likely independent good/poor demand states
scenarios = [
    (400, 150),  # ski good, snowboard good
    (400, 90),   # ski good, snowboard poor
    (250, 150),  # ski poor, snowboard good
    (250, 90),   # ski poor, snowboard poor
]
prob = 0.25

def scenario_profit(x, y, Ds, Db):
    # Fit snowboards first: higher net margin over salvage
    qb = min(y, Db, capacity)
    qs = min(x, Ds, capacity - qb)
    return (
        rev_s * qs + rev_b * qb
        + sal_s * (x - qs) + sal_b * (y - qb)
        - cost_s * x - cost_b * y
    )

def expected_profit(x, y):
    return sum(prob * scenario_profit(x, y, Ds, Db)
               for Ds, Db in scenarios)

best_x = best_y = None
best_value = float("-inf")

for x in range(0, 401):
    for y in range(0, 151):
        value = expected_profit(x, y)
        if value > best_value:
            best_value = value
            best_x, best_y = x, y

print(best_x, best_y, best_value)
```

Output:

```text
400 150 140375.0
```

### 8. Answer

The shop should buy **400 pairs of skis** and **150 snowboards**.

At this choice, the expected profit is:

\[
\frac{171{,}500+163{,}000+128{,}500+98{,}500}{4}
=140{,}375\text{ EUR}.
\]

```json
{
  "objective_value": 140375,
  "objective_label": "expected seasonal profit in EUR",
  "decision": { "pairs_of_skis": 400, "snowboards": 150 },
  "sense": "max",
  "model_class": "two-stage stochastic integer newsvendor problem with shared fitting capacity",
  "assumptions": [
    "I read the demand table as four equally likely good/poor combinations for skis and snowboards, each with probability 1/4.",
    "Purchased quantities are integer numbers of pairs of skis and snowboards.",
    "Items rented out earn rental revenue and are not also salvaged; only unrented items are sold at salvage value.",
    "When the 500-item fitting capacity binds, rentals are allocated to maximise profit, so snowboards are fitted before skis because their net rental-over-salvage margin is higher."
  ]
}
```