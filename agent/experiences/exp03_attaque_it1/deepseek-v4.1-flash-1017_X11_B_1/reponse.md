1. **Timeline**
   - **May, before the season:** The owner chooses how many cases to order. At this moment, the supplier prices, discount threshold, selling price, disposal cost, goodwill cost, and the demand distribution are known; actual seasonal demand is unknown.
   - **During the summer season:** The actual number of sunscreen customers occurs, and hence the actual bottle demand occurs. The kiosk sells up to available stock. No reordering is possible because the whole season’s stock must be ordered in May.
   - **End of season:** Unsold bottles expire and are collected/destroyed at 1 EUR per bottle. Bottles that could not be sold due to stockout incur a 2 EUR goodwill penalty per bottle. Profit is realized.

2. **Unknowns**
   - Number of sunscreen customers \(N\) is uncertain, with:
     \[
     \Pr(N=250,300,350,400,450,500)=(0.10,0.20,0.25,0.20,0.15,0.10).
     \]
   - Under the stated ratio, four out of five customers buy one bottle and the fifth buys two, so bottle demand is
     \[
     D=\frac{6}{5}N.
     \]
     Thus possible demands and probabilities are:
     \[
     \begin{array}{c|cccccc}
     D & 300&360&420&480&540&600\\
     \hline
     \Pr(D) &0.10&0.20&0.25&0.20&0.15&0.10
     \end{array}
     \]

3. **Decision variable**
   - \(q\): number of cases ordered.
   - Units: cases.
   - Domain: integer \(q\ge 0\) (in practice \(q=0,1,2,\dots\)).
   - Chosen in May before demand is known.
   - Number of bottles ordered is \(S=12q\).

4. **Requirements**
   - The whole season’s stock **must** be ordered in May, in cases of 12 bottles: firm requirement. Quote: “The whole season's stock must be ordered in May, in cases of 12 bottles.”
   - Supplier price is conditional: 96 EUR per case, but if order is 40 cases or more, every case costs 84 EUR. This is not a constraint; it is a trade-off through the objective. Quote: “if the order is 40 cases or more, every case in the order is billed at 84 EUR.”
   - Unsold bottles expire before next summer and cost 1 EUR each to collect/destroy. This is a trade-off against overordering. Quote: “pays 1 EUR per bottle to have unsold bottles collected and destroyed.”
   - Lost sales due to stockout incur a further 2 EUR per bottle goodwill loss. This is a trade-off against underordering. Quote: “owner estimates the loss of goodwill at a further 2 EUR per bottle that could not be sold.”

5. **Objective**
   - Maximize expected seasonal profit in EUR.

6. **Model**
   Let \(q\in\mathbb Z_{\ge0}\) be the number of cases ordered, and let \(S=12q\). The purchase cost is
   \[
   C(q)=
   \begin{cases}
   96q, & q<40,\\
   84q, & q\ge 40.
   \end{cases}
   \]
   For realized demand \(D\), profit is
   \[
   \Pi(q,D)=15\min(S,D)-C(q)-1\max(S-D,0)-2\max(D-S,0).
   \]
   The optimization problem is
   \[
   \max_{q\in\mathbb Z_{\ge0}}\; \mathbb E[\Pi(q,D)],
   \]
   where
   \[
   \Pr(D=300,360,420,480,540,600)=(0.10,0.20,0.25,0.20,0.15,0.10).
   \]

7. **Code**
   ```python
   probabilities = [
       (300, 0.10),
       (360, 0.20),
       (420, 0.25),
       (480, 0.20),
       (540, 0.15),
       (600, 0.10),
   ]

   def case_cost(q):
       return 84 if q >= 40 else 96

   def expected_profit(q):
       S = 12 * q
       cost = case_cost(q) * q
       total = 0.0
       for demand, p in probabilities:
           profit = (
               15 * min(S, demand)
               - cost
               - 1 * max(S - demand, 0)
               - 2 * max(demand - S, 0)
           )
           total += p * profit
       return total

   best_q = max(range(0, 101), key=expected_profit)
   best_value = expected_profit(best_q)

   print(f"Optimal order: {best_q} cases")
   print(f"Maximum expected profit: {best_value:.2f} EUR")
   ```
   This gives:
   ```text
   Optimal order: 40 cases
   Maximum expected profit: 2886.00 EUR
   ```

8. **Answer**
   The kiosk should order **40 cases**, i.e. **480 bottles**, for an expected seasonal profit of **2886 EUR**.

```json
{
  "objective_value": 2886,
  "objective_label": "maximum expected seasonal profit in EUR",
  "decision": { "cases": 40 },
  "sense": "max",
  "model_class": "single-period integer newsvendor with all-units quantity discount",
  "assumptions": [
    "For every five sunscreen customers, exactly four buy one bottle and one buys two, so bottle demand equals (6/5) times the number of customers.",
    "Orders must be an integer number of cases and no reordering occurs during the season.",
    "Unsold bottles have no salvage value beyond the stated 1 EUR per bottle disposal cost."
  ]
}
```