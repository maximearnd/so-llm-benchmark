1. **Timeline**
   - **Day before the evening peak:** The duty manager decides how many shuttles \(n\) to charter. Known at this time: flight passenger loads, the independent 70% probability that each flight is within the peak window, the shuttle capacity of \(88\) passengers per shuttle, shuttle cost \(540\) EUR each, taxi cost \(26\) EUR per passenger, and the 95% quality rule. Unknown: which flights will actually be within the peak.
   - **During the evening peak:** The flights’ peak/on-time statuses are realized, so total peak demand \(S\) is determined.
   - **After demand is observed:** If \(S > 88n\), taxis are called for the excess \(S-88n\) passengers and reimbursed at 26 EUR/passenger. If \(S \le 88n\), no taxis are used.

2. **Unknowns**
   Let \(B_i \in \{0,1\}\) indicate whether flight \(i\) lands within the peak window, with
   \[
   B_i \sim \mathrm{Bernoulli}(0.7)
   \]
   independently across flights. The passenger loads are
   \[
   (40,55,65,70,80,95,95,100,105,115,120).
   \]
   The total peak demand is
   \[
   S=\sum_{i=1}^{11} w_i B_i.
   \]
   The taxi requirement for a chosen \(n\) is
   \[
   Y(S,n)=\max(0,S-88n).
   \]

3. **Decision variables**
   - \(n\): number of shuttles chartered, integer \(n\ge 0\), units = shuttles, chosen the day before.
   - \(Y(\omega)\): number of passengers carried by taxis if outcome \(\omega\) occurs, nonnegative, units = passengers, determined after \(S\) is observed.

4. **Requirements**
   - Shuttle capacity: each shuttle carries \(22 \times 4 = 88\) passengers during the evening peak.
   - Quality charter: “on at least 95% of evenings, every passenger must be carried by the shuttles alone.” This is a **firm requirement**:
     \[
     \mathbb P(S \le 88n)\ge 0.95.
     \]
   - Taxis may be used if shuttles cannot absorb everybody: “If the chartered shuttles cannot absorb everybody, the airport calls taxis.” This is allowed but costly.
   - Shuttle charter cost is \(540\) EUR per shuttle; taxi reimbursement is \(26\) EUR per excess passenger. These are **traded off in the objective**.
   - \(n\) must be a nonnegative integer, and it is chosen before flight outcomes are known.

5. **Objective**
   Minimize expected total cost:
   \[
   \min\ 540n + 26\,\mathbb E\!\left[(S-88n)^+\right],
   \]
   subject to the 95% service-level constraint.

6. **Model**
   Let \(w_i\) be the passenger loads and \(B_i\sim\mathrm{Bernoulli}(0.7)\) independently. Define
   \[
   S=\sum_{i=1}^{11} w_iB_i.
   \]
   The optimization model is
   \[
   \min_{n\in\mathbb Z_{\ge 0}}\quad
   540n + 26\,\mathbb E\left[(S-88n)^+\right]
   \]
   subject to
   \[
   \mathbb P(S\le 88n)\ge 0.95.
   \]
   Equivalently, with scenario probabilities \(p_s=\mathbb P(S=s)\),
   \[
   \min_{n,Y_s}\ 540n+26\sum_s p_sY_s
   \]
   subject to
   \[
   Y_s\ge s-88n,\quad Y_s\ge0,
   \]
   and
   \[
   \sum_{s\le 88n}p_s\ge0.95,
   \quad n\in\mathbb Z_{\ge0}.
   \]

   Checking the boundary:
   - For \(n=9\), capacity is \(9\cdot88=792\). The probability of no taxis is about
     \[
     \mathbb P(S\le792)=0.839796<0.95,
     \]
     so \(n=9\) is infeasible.
   - For \(n=10\), capacity is \(880\). The probability of no taxis is
     \[
     \mathbb P(S\le880)=0.963278\ge0.95,
     \]
     so \(n=10\) is feasible.

   For \(n=10\), taxi demand is positive only when the total late-flight load is below 60. This occurs only if no flight is late, or if the 40-passenger flight alone is late, or if the 55-passenger flight alone is late:
   \[
   \mathbb E[(S-880)^+]
   =60(0.7^{11})+20(0.3\cdot0.7^{10})+5(0.3\cdot0.7^{10})
   =1.39825248255.
   \]
   Therefore
   \[
   \text{expected total cost}
   =10(540)+26(1.39825248255)
   =5436.3545645463\text{ EUR}.
   \]
   Chartering 11 shuttles would avoid all taxi costs but cost \(11\cdot540=5940\) EUR, which is higher.

7. **Code**
   ```python
   from collections import defaultdict

   weights = [40, 55, 65, 70, 80, 95, 95, 100, 105, 115, 120]
   p = 0.7
   q = 1 - p

   shuttle_cost = 540
   passengers_per_shuttle = 22 * 4  # 88
   taxi_cost = 26
   alpha = 0.95

   # Distribution of total peak demand S.
   dist = {0: 1.0}
   for w in weights:
       new_dist = defaultdict(float)
       for s, prob in dist.items():
           new_dist[s] += prob * q       # flight is late, contributes 0
           new_dist[s + w] += prob * p   # flight is in peak, contributes w
       dist = dict(new_dist)

   best = None

   max_n = sum(weights) // passengers_per_shuttle + 3
   for n in range(max_n + 1):
       capacity = passengers_per_shuttle * n
       no_taxi_prob = sum(prob for s, prob in dist.items() if s <= capacity)

       if no_taxi_prob + 1e-12 < alpha:
           continue

       expected_excess = sum(
           prob * max(0, s - capacity)
           for s, prob in dist.items()
       )
       expected_cost = shuttle_cost * n + taxi_cost * expected_excess

       if best is None or expected_cost < best[0]:
           best = (expected_cost, n, no_taxi_prob, expected_excess)

   best_cost, best_n, best_prob, best_excess = best
   print("shuttles =", best_n)
   print("expected_total_cost_EUR =", best_cost)
   print("probability_no_taxis =", best_prob)
   print("expected_taxi_passengers =", best_excess)
   ```

8. **Answer**
   The airport should charter **10 shuttles**. This gives about a \(96.33\%\) chance that all peak passengers are carried by shuttles alone, satisfying the 95% rule, at an expected total cost of approximately **5436.35 EUR** per evening.

```json
{
  "objective_value": 5436.3545645463,
  "decision": { "shuttles": 10 },
  "sense": "min",
  "model_class": "chance-constrained stochastic integer program with taxi recourse",
  "assumptions": [
    "Each flight independently lands within the peak window with probability 0.70.",
    "A flight either contributes its full passenger load inside the peak or none inside the peak if late.",
    "Each chartered shuttle provides 88 passenger spaces during the evening peak.",
    "The 95% rule is a hard chance constraint.",
    "The objective is to minimize expected shuttle charter cost plus expected taxi reimbursement cost.",
    "Taxis are always available and charged linearly at 26 EUR per excess passenger."
  ]
}
```