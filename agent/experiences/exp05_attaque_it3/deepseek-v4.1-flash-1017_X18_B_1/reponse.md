1. **Timeline**
   - **Before the season starts:** The shop chooses how many pairs of skis and snowboards to buy. At this moment it knows purchase costs, rental prices, salvage values, the workshop capacity, the demand distributions, and the 60% probability of a good season, but it does **not** know the actual snow/season type.
   - **Season type is revealed:** The shop learns whether the season is good or poor, and therefore learns the realized skier and snowboarder demands.
   - **Opening weeks / fitting:** The shop decides how many available skis and snowboards to fit and rent. It knows the purchased inventory, the realized demands, and the 500-item workshop capacity.
   - **End of season:** Any unrented equipment is sold to the second-hand dealer at the known salvage prices.

2. **Unknowns**
   - The uncertain variable is the season type: good with probability 0.6 or poor with probability 0.4.
   - If good: ski demand is 400 pairs, snowboard demand is 150.
   - If poor: ski demand is 250 pairs, snowboard demand is 90.
   - The two demands are perfectly correlated through the same snow state.

3. **Decision variables**
   - \(x\): pairs of skis purchased before the season. Units: pairs. Domain: nonnegative integers. Chosen before the season type is known.
   - \(y\): snowboards purchased before the season. Units: snowboards. Domain: nonnegative integers. Chosen before the season type is known.
   - \(q^s_S\): pairs of skis rented/fitted in scenario \(s\in\{G,P\}\). Units: pairs. Domain: nonnegative integers. Chosen after observing scenario \(s\).
   - \(q^s_B\): snowboards rented/fitted in scenario \(s\in\{G,P\}\). Units: snowboards. Domain: nonnegative integers. Chosen after observing scenario \(s\).

4. **Requirements**
   - **Workshop capacity:** At most 500 items can be fitted in total. This is a firm requirement: “The workshop can fit at most 500 items”.
   - **Inventory limits:** Cannot rent more than was purchased: \(q^s_S\le x\), \(q^s_B\le y\). This is physical and firm.
   - **Demand limits:** Cannot rent more than realized demand: \(q^s_S\le d^s_S\), \(q^s_B\le d^s_B\). This is firm from the stated demands; unserved customers are lost: “A customer whose equipment cannot be fitted is not served.”
   - **Integer quantities:** Skis and snowboards are item counts, so decision variables are nonnegative integers.
   - **No obligation to satisfy all demand:** This is traded off through profit, not imposed as a service constraint. The shop “wants the highest expected profit”.

5. **Objective**
   - Maximize expected seasonal profit, in EUR:
     \[
     \text{expected rental revenue} + \text{expected salvage revenue} - \text{purchase cost}.
     \]

6. **Model**
   Let \(s\in\{G,P\}\), with probabilities \(p_G=0.6\), \(p_P=0.4\). Demands:
   \[
   d^G_S=400,\quad d^P_S=250,\quad d^G_B=150,\quad d^P_B=90.
   \]
   Prices:
   \[
   c_S=180,\ c_B=220,\quad r_S=520,\ r_B=600,\quad v_S=90,\ v_B=100.
   \]
   The optimization is:
   \[
   \max \sum_{s\in\{G,P\}} p_s
   \left[
   r_S q^s_S+r_B q^s_B
   +v_S(x-q^s_S)+v_B(y-q^s_B)
   \right]
   -c_S x-c_B y
   \]
   subject to, for both scenarios \(s\in\{G,P\}\):
   \[
   q^s_S \le x,\qquad q^s_S \le d^s_S,
   \]
   \[
   q^s_B \le y,\qquad q^s_B \le d^s_B,
   \]
   \[
   q^s_S+q^s_B \le 500,
   \]
   \[
   x,y,q^G_S,q^G_B,q^P_S,q^P_B\in\mathbb Z_{\ge 0}.
   \]

   Equivalently, for fixed inventory, because renting a snowboard has net fitted-item value \(600-100=500\) versus \(520-90=430\) for skis, when capacity binds the shop first rents as many snowboards as possible, then skis.

7. **Python code**
```python
from math import isclose

# Parameters
prob = {"good": 0.6, "poor": 0.4}
demand = {
    "good": (400, 150),  # skis, snowboards
    "poor": (250, 90),
}

cost_ski, cost_board = 180, 220
rent_ski, rent_board = 520, 600
salvage_ski, salvage_board = 90, 100
capacity = 500

def scenario_profit(x, y, d_ski, d_board):
    # For fixed inventory, rent high net-contribution snowboards first,
    # then skis, subject to demand and capacity.
    available_ski = min(x, d_ski)
    available_board = min(y, d_board)

    q_board = min(available_board, capacity)
    q_ski = min(available_ski, capacity - q_board)

    rental_revenue = rent_ski * q_ski + rent_board * q_board
    salvage_revenue = (
        salvage_ski * (x - q_ski)
        + salvage_board * (y - q_board)
    )
    purchase_cost = cost_ski * x + cost_board * y
    return rental_revenue + salvage_revenue - purchase_cost

best_profit = float("-inf")
best_x = best_y = None

# No reason to buy more than maximum possible demand in any scenario.
for x in range(401):       # 0..400 skis
    for y in range(151):   # 0..150 snowboards
        expected_profit = 0.0
        for season in prob:
            d_ski, d_board = demand[season]
            expected_profit += prob[season] * scenario_profit(x, y, d_ski, d_board)

        if expected_profit > best_profit + 1e-9:
            best_profit = expected_profit
            best_x, best_y = x, y

print("Buy skis:", best_x)
print("Buy snowboards:", best_y)
print("Expected profit:", best_profit)
```

This gives:
- Skis: 350 pairs
- Snowboards: 150
- Expected profit: 146,800 EUR

Check:
- Good season: rent 350 skis and 150 snowboards, profit \(350(520)+150(600)-350(180)-150(220)=176{,}000\).
- Poor season: rent 250 skis and 90 snowboards, salvage 100 skis and 60 snowboards, profit \(250(520)+90(600)+100(90)+60(100)-350(180)-150(220)=103{,}000\).
- Expected profit: \(0.6(176{,}000)+0.4(103{,}000)=146{,}800\).

8. **Answer**
   The shop should buy **350 pairs of skis** and **150 snowboards**. The maximum expected seasonal profit is **146,800 EUR**.

```json
{
  "objective_value": 146800,
  "objective_label": "expected seasonal profit in EUR",
  "decision": {
    "pairs_of_skis": 350,
    "snowboards": 150
  },
  "sense": "max",
  "model_class": "two-stage stochastic integer linear programming",
  "assumptions": [
    "Quantities of skis and snowboards are nonnegative integers.",
    "All rentals during the season require fitting and count against the 500-item workshop capacity.",
    "Unrented equipment is salvaged at the stated end-of-season prices.",
    "When fitting capacity binds, the shop can choose which customers to serve so as to maximize profit."
  ]
}
```