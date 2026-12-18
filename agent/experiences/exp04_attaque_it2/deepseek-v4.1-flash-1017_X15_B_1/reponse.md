1. **Timeline**
   - **April, before the summer deficit is known:** choose how many water rights \(x\) to buy, in blocks of 50 thousand m\(^3\). Known at this moment: the deficit distribution, all prices, the tanker capacity, and the rationing penalty.
   - **Summer:** the actual deficit \(D\) becomes known.
   - **After the deficit is known:** use the rights to reduce the deficit, then use tanker trucks up to 150 thousand m\(^3\), and ration any remaining shortfall. Unused rights are lost.

2. **Unknowns**
   - The summer deficit \(D\) is uncertain:
     \[
     D\in\{200,350,500,700\}\text{ thousand m}^3
     \]
     with probabilities \(0.3,0.4,0.2,0.1\), respectively.

3. **Decision variables**
   - \(x\): water rights bought in April, in thousand m\(^3\), with
     \[
     x\in\{0,50,100,\ldots,700\}.
     \]
     Chosen before \(D\) is known.
   - For each scenario \(s\), \(y_s\): tanker truck water used after the deficit is known, in thousand m\(^3\), with \(0\le y_s\le150\).
   - For each scenario \(s\), \(z_s\): rationed/unserved water, in thousand m\(^3\), with \(z_s\ge0\).

4. **Requirements**
   - Rights must be bought in blocks of 50 thousand m\(^3\): the text says “in blocks of 50 thousand m\(^3\).” This is a firm restriction.
   - Tanker capacity is at most 150 thousand m\(^3\): “the trucking company can deliver at most 150 thousand m\(^3\).” This is a firm restriction.
   - Any remaining deficit is rationed and penalized at 3.60 EUR/m\(^3\): “Any remaining shortfall is handled by rationing, which the board values at 3.60 EUR per m\(^3\).” This is allowed but costly, so it is traded off in the objective.
   - Unused rights are lost: “Rights that are not used are lost.” This is a firm restriction.

5. **Objective**
   - Minimize expected total cost in EUR:
     \[
     \min \; 400x+\sum_s p_s(1300y_s+3600z_s),
     \]
     where the coefficients are EUR per thousand m\(^3\).

6. **Model**
   Let \(S=\{1,2,3,4\}\), with \(D=(200,350,500,700)\) and \(p=(0.3,0.4,0.2,0.1)\).
   \[
   \begin{aligned}
   \min \quad & 400x+\sum_{s\in S}p_s(1300y_s+3600z_s)\\
   \text{s.t.}\quad
   & x+y_s+z_s\ge D_s && \forall s\in S\\
   & 0\le y_s\le150 && \forall s\in S\\
   & z_s\ge0 && \forall s\in S\\
   & x=50n,\quad n\in\{0,1,\ldots,14\}.
   \end{aligned}
   \]

7. **Code**
   ```python
   D = [200, 350, 500, 700]
   p = [0.3, 0.4, 0.2, 0.1]
   blocks = list(range(0, 701, 50))
   cR, cT, cS = 400.0, 1300.0, 3600.0
   T = 150.0

   def cost(x, d):
       shortage = max(d - x, 0.0)
       y = min(shortage, T)
       z = max(shortage - T, 0.0)
       return cR*x + cT*y + cS*z

   opt_cost, opt_x = min(
       (sum(pr * cost(x, d) for d, pr in zip(D, p)), x)
       for x in blocks
   )

   ration_prob = sum(
       pr for d, pr in zip(D, p)
       if max(d - opt_x - T, 0.0) > 0
   )

   meanD = sum(d * pr for d, pr in zip(D, p))
   det_cost, avg_x = min((cost(x, meanD), x) for x in blocks)
   avg_plan_expected = sum(pr * cost(avg_x, d) for d, pr in zip(D, p))
   saving = avg_plan_expected - opt_cost

   perfect_expected = sum(
       pr * min(cost(x, d) for x in blocks)
       for d, pr in zip(D, p)
   )
   evpi = opt_cost - perfect_expected

   print("x* =", opt_x)
   print("minimum expected cost =", opt_cost)
   print("ration probability =", ration_prob)
   print("average-deficit plan x =", avg_x)
   print("saving vs average-deficit plan =", saving)
   print("perfect forecast value =", evpi)
   ```

8. **Answer**
   - Buy **500 thousand m\(^3\)** of reservoir rights.
   - The minimum expected cost is **237,500 EUR**.
   - The probability of rationing under this plan is **0.1**, or **10%**.
   - The board saves **22,000 EUR** in expected cost compared with the deterministic plan based on the average deficit \(E[D]=370\) thousand m\(^3\), which would buy 400 thousand m\(^3\) of rights.
   - A perfect forecast before the April decision would be worth **89,500 EUR** in expected cost.

```json
{
  "objective_value": 89500,
  "objective_label": "Value of a perfect forecast of the summer deficit (EUR)",
  "decision": {
    "water_rights_to_buy_thousand_m3": 500,
    "minimum_expected_cost_EUR": 237500,
    "probability_of_rationing": 0.1,
    "expected_saving_vs_average_deficit_plan_EUR": 22000,
    "perfect_forecast_value_EUR": 89500
  },
  "sense": "min",
  "model_class": "Two-stage stochastic linear program with discrete 50-block first-stage purchase",
  "assumptions": [
    "The average-deficit plan is the deterministic optimum for D=E[D]=370 thousand m3, with the 50 thousand m3 block restriction, so it buys 400 thousand m3.",
    "A perfect forecast is available before the April rights-purchase decision.",
    "Costs are linear and rationing is a costed recourse option rather than a hard prohibition.",
    "Buying more than 700 thousand m3 is never optimal because it would exceed every possible deficit and merely increase cost."
  ]
}
```