1. **Timeline**
   1. Before the season, the shop chooses how many pairs of skis \(x\) and how many snowboards \(y\) to buy. It knows purchase costs, rental revenues, salvage values, workshop capacity, and the demand distribution, but not the actual snow/demand outcome.
   2. Demand is realised as one of four equally weighted good/poor combinations for skis and snowboards.
   3. During the opening weeks, the workshop can fit at most 500 rented items. Given realised demand and purchased inventory, the shop chooses which rentable items to fit/serve; customers who cannot be fitted are not served.
   4. At the end of the season, all purchased equipment that was not rented out is sold at the stated salvage values.

2. **Unknowns**
   - Ski demand: 400 pairs in a good state, 250 in a poor state.
   - Snowboard demand: 150 in a good state, 90 in a poor state.
   - Under my reading, ski and snowboard demand states are independent, so the four combinations are equally weighted:

   \[
   \begin{array}{c|c|c|c}
   i & D^S_i & D^B_i & p_i\\
   \hline
   1 & 400 & 150 & 1/4\\
   2 & 400 & 90 & 1/4\\
   3 & 250 & 150 & 1/4\\
   4 & 250 & 90 & 1/4
   \end{array}
   \]

3. **Decision variables**
   - \(x\): integer number of pairs of skis bought before the season, \(x\in\mathbb Z_+\).
   - \(y\): integer number of snowboards bought before the season, \(y\in\mathbb Z_+\).
   - For each scenario \(i\), \(r^S_i\): integer number of pairs of skis rented/fitted in that scenario, chosen after demand is known.
   - For each scenario \(i\), \(r^B_i\): integer number of snowboards rented/fitted in that scenario, chosen after demand is known.

4. **Requirements**
   - \(r^S_i\le x\), \(r^B_i\le y\): cannot rent more equipment than was bought. This is firm.
   - \(r^S_i\le D^S_i\), \(r^B_i\le D^B_i\): cannot serve more than realised demand. This is firm.
   - \(r^S_i+r^B_i\le 500\): the workshop has capacity. The text says it “can fit at most 500 items”; and “A customer whose equipment cannot be fitted is not served.” This is a firm constraint.
   - Purchase costs, rental revenues, and salvage values are economic trade-offs: “180 EUR per pair of skis”, “220 EUR per snowboard”, “brings in 520 EUR”, “600 EUR”, and leftovers are “sold … for 90 EUR … and 100 EUR”.
   - Objective: “The shop wants the highest expected profit for the season.” This is a maximisation objective.

5. **Objective**
   Maximise expected seasonal profit:
   \[
   \mathbb E\left[
   520R_S+600R_B+90(x-R_S)+100(y-R_B)-180x-220y
   \right],
   \]
   where \(R_S,R_B\) are the rented quantities in the realised scenario.

6. **Model**
   Let \(i=1,\dots,4\) index the four equally likely demand scenarios. The model is:
   \[
   \max \frac14\sum_{i=1}^4
   \left[
   520r^S_i+600r^B_i+90(x-r^S_i)+100(y-r^B_i)
   \right]
   -180x-220y
   \]
   subject to, for all \(i\):
   \[
   0\le r^S_i\le x,\qquad
   0\le r^S_i\le D^S_i,
   \]
   \[
   0\le r^B_i\le y,\qquad
   0\le r^B_i\le D^B_i,
   \]
   \[
   r^S_i+r^B_i\le 500,
   \]
   \[
   x,y,r^S_i,r^B_i\in\mathbb Z_+.
   \]

   Equivalently, the objective can be simplified to
   \[
   \max \frac14\sum_{i=1}^4
   \left[430r^S_i+500r^B_i\right]-90x-120y.
   \]

7. **Code**
```python
scenarios = [
    (400, 150),
    (400, 90),
    (250, 150),
    (250, 90),
]
p = 0.25
CAP = 500

def scenario_profit(x, y, ds, db):
    # Boards have higher net rental margin over salvage than skis:
    # boards: 600 - 100 = 500; skis: 520 - 90 = 430.
    rb = min(y, db)
    remaining_capacity = max(0, CAP - rb)
    rs = min(x, ds, remaining_capacity)

    revenue_rented = 520 * rs + 600 * rb
    salvage = 90 * (x - rs) + 100 * (y - rb)
    purchase_cost = 180 * x + 220 * y
    return revenue_rented + salvage - purchase_cost

def expected_profit(x, y):
    return sum(p * scenario_profit(x, y, ds, db)
               for ds, db in scenarios)

best_val = None
best_x = None
best_y = None

for x in range(0, 401):   # no need to buy more than max ski demand
    for y in range(0, 151):  # no need to buy more than max snowboard demand
        val = expected_profit(x, y)
        if best_val is None or val > best_val:
            best_val = val
            best_x = x
            best_y = y

print("skis =", best_x)
print("snowboards =", best_y)
print("expected profit =", best_val)
```

This gives:
```text
skis = 400
snowboards = 150
expected profit = 140375.0
```

8. **Answer**
   The shop should buy **400 pairs of skis** and **150 snowboards**. The maximum expected seasonal profit is **EUR 140,375**.

   The scenario profits at \((x,y)=(400,150)\) are:
   - good ski / good snowboard: fit 350 skis and 150 snowboards, profit EUR 171,500;
   - good ski / poor snowboard: profit EUR 163,000;
   - poor ski / good snowboard: profit EUR 128,500;
   - poor ski / poor snowboard: profit EUR 98,500.

   Average:
   \[
   \frac{171500+163000+128500+98500}{4}=140375.
   \]

```json
{
  "objective_value": 140375,
  "objective_label": "maximum expected seasonal profit in EUR",
  "decision": {
    "skis_pairs": 400,
    "snowboards": 150
  },
  "sense": "max",
  "model_class": "two-stage stochastic integer program with recourse and a shared workshop capacity",
  "assumptions": [
    "I treat ski and snowboard demand states as independent, giving four equally likely good/poor combinations.",
    "Purchased quantities and rented quantities are integer numbers of pairs/items.",
    "When workshop capacity binds, the mix of fitted skis and snowboards is chosen to maximise profit; snowboards have priority because their net rental margin over salvage is higher.",
    "All purchased equipment not rented during the season is sold at the stated salvage values."
  ]
}
```