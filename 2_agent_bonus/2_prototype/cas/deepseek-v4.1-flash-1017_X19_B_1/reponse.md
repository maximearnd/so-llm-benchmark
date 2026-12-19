1. **Timeline**
   - **Now, before the quarter:** The organisation chooses the number of vans to lease for the whole quarter. At this moment it knows the three possible weekly-order levels, their probabilities, van capacity, lease cost, courier cost/capacity, cancellation cost, and the 13-week horizon. It does **not** know the supermarket contract outcome.
   - **First days of the quarter:** The supermarket contract outcome is learned: weekly demand is 800, 1,100, or 1,500 boxes. This level then stays fixed for all 13 weeks.
   - **Each week after demand is known:** Given the fixed fleet and the revealed demand level, boxes are allocated first to vans, then to the courier up to 300 boxes/week, then any remainder is cancelled. Because demand is constant within the quarter under each scenario, these weekly recourse decisions are identical each week.

2. **Unknowns**
   - The uncertain quantity is the weekly demand level:
     - 800 boxes/week with probability 0.5,
     - 1,100 boxes/week with probability 0.3,
     - 1,500 boxes/week with probability 0.2.
   - Lease cost, courier cost \(6.50\), courier cap \(300\) boxes/week, cancellation cost \(9+2=11\) EUR/box, and van capacity are known.

3. **Decision variables**
   - \(n\): number of vans leased for the whole quarter; integer, \(n\ge 0\); chosen **before** the demand level is known.
   - For each demand scenario \(s\):
     - \(v_s\): boxes/week delivered by van; integer, \(v_s\ge 0\); chosen after scenario \(s\) is known.
     - \(c_s\): boxes/week sent by courier; integer, \(0\le c_s\le 300\); chosen after scenario \(s\) is known.
     - \(k_s\): boxes/week cancelled; integer, \(k_s\ge 0\); chosen after scenario \(s\) is known.

4. **Requirements**
   - Lease applies for the whole quarter: **firm** (“Leases are for the whole quarter”).
   - Each van carries \(50\) boxes/round, does \(2\) rounds/day and \(5\) days/week, so weekly capacity per van is \(50\times2\times5=500\) boxes/week: **firm technical requirement** (“does 2 delivery rounds a day, 5 days a week, and carries 50 boxes per round”).
   - The revealed demand level stays fixed for all 13 weeks: **firm scenario assumption** (“the level then stays the same for all 13 weeks”).
   - Courier can take at most 300 boxes/week: **firm capacity limit** (“they can take at most 300 of our boxes a week”).
   - If boxes cannot go by van or courier, they are cancelled: **firm operational rule** (“If a box can't go out by van or courier, we cancel it”).
   - Lease cost, courier cost, and cancellation cost are **trade-offs** to be balanced in the objective (“lowest expected cost for the quarter”).

5. **Objective**
   - Minimise expected total quarterly cost in EUR, including van leases, courier charges, and cancellation penalties.

6. **Model**
   Let scenarios be \(s\in\{0,1,2\}\) with
   \[
   p=(0.5,0.3,0.2),\qquad d=(800,1100,1500).
   \]
   Weekly van capacity is \(500n\). Quarterly lease cost per van is \(3\times 3800=11400\) EUR. Courier cost is \(6.5\) EUR/box, courier cap is 300 boxes/week, and cancellation cost is \(11\) EUR/box.

   Minimise
   \[
   11400n+13\sum_{s}p_s(6.5c_s+11k_s)
   \]
   subject to
   \[
   v_s \le 500n \quad \forall s,
   \]
   \[
   v_s+c_s+k_s=d_s \quad \forall s,
   \]
   \[
   0\le c_s\le 300 \quad \forall s,
   \]
   \[
   n,v_s,c_s,k_s\ge 0,\quad n,v_s,c_s,k_s\in\mathbb Z.
   \]
   At optimum, within each scenario, boxes are carried by vans as much as possible, then couriered up to 300/week, then cancelled, because \(6.5<11\).

7. **Python code**
```python
from math import ceil

p = [(0.5, 800), (0.3, 1100), (0.2, 1500)]
capacity_per_van_per_week = 50 * 2 * 5  # 500 boxes/week
courier_price = 6.5
courier_cap = 300
cancel_cost = 11
weeks = 13
lease_cost_per_van_quarter = 3800 * 3  # 3 months in the quarter

def weekly_logistics_cost(excess):
    courier = min(max(excess, 0), courier_cap)
    cancelled = max(excess - courier_cap, 0)
    return courier * courier_price + cancelled * cancel_cost

best = None
max_demand = max(d for _, d in p)
max_n = ceil(max_demand / capacity_per_van_per_week)

for n in range(max_n + 2):
    lease_cost = n * lease_cost_per_van_quarter
    expected_weekly_cost = sum(
        prob * weekly_logistics_cost(max(d - n * capacity_per_van_per_week, 0))
        for prob, d in p
    )
    total_cost = lease_cost + weeks * expected_weekly_cost
    if best is None or total_cost < best[0]:
        best = (total_cost, n, expected_weekly_cost)

objective_value, optimal_vans, expected_weekly_cost = best

print("optimal_vans =", optimal_vans)
print("expected_total_quarterly_cost_EUR =", objective_value)
```

   Evaluating the relevant possibilities:
   - \(n=0\): cost \(=129{,}740\) EUR
   - \(n=1\): cost \(=69{,}640\) EUR
   - \(n=2\): cost \(=36{,}125\) EUR
   - \(n=3\): cost \(=34{,}200\) EUR
   - \(n=4\): cost \(=45{,}600\) EUR

   The minimum is at \(n=3\).

8. **Answer**
   Lease **3 vans** for the quarter. This gives weekly capacity \(3\times500=1500\) boxes, enough to cover even the maximum possible demand scenario, so no courier or cancellation costs are incurred. The expected total quarterly cost is **34,200 EUR**.

```json
{
  "objective_value": 34200.0,
  "objective_label": "EUR expected total quarterly cost (leases, courier and cancellations)",
  "decision": { "vans": 3 },
  "sense": "min",
  "model_class": "two-stage stochastic integer linear program with wait-and-see weekly recourse",
  "assumptions": [
    "The quarter is 3 months, so lease cost per van is 3 x 3800 = 11400 EUR for the quarter.",
    "The van leasing decision is made before the supermarket contract outcome is known.",
    "Courier capacity is per week and cannot be shifted between weeks.",
    "Weekly demand is the same for all 13 weeks within each contract scenario.",
    "The organisation is risk-neutral and minimises expected cost under the stated probabilities.",
    "Boxes are integer quantities; the reported optimal integer solution is used."
  ]
}
```