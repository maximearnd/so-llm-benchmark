1. **Timeline**
   1. Before the quarter begins, the pharmacy chooses the order quantity from its usual wholesaler. At this moment the demand probabilities and all costs are known, but actual quarterly demand is not known.
   2. During the quarter, the epidemic season determines actual demand: normal, flu, or severe flu.
   3. After the quarter’s demand is realized, if stock is short, the pharmacy can borrow boxes from the university hospital, using its own van. At this moment the order quantity and the shortage are known.
   4. If a shortage remains after borrowing, the pharmacy obtains the remaining boxes from the emergency distributor. At this moment the order quantity, demand, and borrowed quantity are known. Under the interpretation used here, this emergency fallback is available in all demand states, including severe flu.

2. **Unknowns**
   - Quarterly demand \(D\) is uncertain:
     \[
     P(D=800)=0.55,\quad P(D=1100)=0.30,\quad P(D=1300)=0.15.
     \]
   - Costs, the 100-box borrowing cap, and the fact that leftovers expire are known with certainty.

3. **Decision variables**
   - \(Q\): boxes ordered from the usual wholesaler at the start of the quarter. Units: boxes/quarter. Domain: integer \(Q\ge 0\). Chosen before demand is known.
   - \(B_s\): boxes borrowed from the university hospital if demand state \(s\) occurs. Units: boxes. Domain: integer \(0\le B_s\le 100\). Chosen after demand state \(s\) is known.
   - \(E_s\): boxes bought from the emergency distributor if demand state \(s\) occurs. Units: boxes. Domain: integer \(E_s\ge 0\). Chosen after demand and borrowing decision are known, or equivalently after the residual shortage is known.

4. **Requirements**
   - No patient may go without the drug: this is a firm constraint. Text: “The hospital board is clear that no patient may go without the drug.”
   - At most 100 boxes may be borrowed from the university hospital: firm capacity. Text: “It can borrow up to 100 boxes from the university hospital nearby.”
   - The usual wholesaler supplies at 200 EUR per box: cost term, traded off against shortage costs.
   - Borrowing costs 350 EUR per box: cost term, traded off against ordering more.
   - Emergency delivery costs 600 EUR per box: cost term, traded off against ordering more.
   - Leftover boxes expire and are destroyed: no salvage value.
   - The objective is to minimize expected quarterly cost: “The pharmacy wants the lowest expected quarterly cost.”
   - I interpret the severe-flu transport note as not removing the van recourse, and I model any residual severe-flu shortage like the other quarters: after the 100-box van limit, the emergency distributor supplies the rest at 600 EUR per box.

5. **Objective**
   Minimize the expected total quarterly cost in EUR:
   \[
   200Q+\sum_s p_s\left(350B_s+600E_s\right).
   \]

6. **Model**
   Let the demand scenarios be indexed by \(s\in\{N,F,S\}\), with
   \[
   d_N=800,\quad d_F=1100,\quad d_S=1300,
   \]
   and
   \[
   p_N=0.55,\quad p_F=0.30,\quad p_S=0.15.
   \]
   The integer program is
   \[
   \begin{aligned}
   \min\quad & 200Q+\sum_{s\in\{N,F,S\}} p_s(350B_s+600E_s)\\
   \text{s.t.}\quad
   & Q+B_s+E_s \ge d_s && \forall s,\\
   & 0\le B_s\le 100 && \forall s,\\
   & E_s\ge 0 && \forall s,\\
   & Q,B_s,E_s\in\mathbb{Z}_+.
   \end{aligned}
   \]
   Because all shortage costs are positive, \(B_s\) and \(E_s\) will be zero when not needed and will be used at the cheapest available option first.

   Equivalently, for order quantity \(Q\), shortage in demand state \(s\) is
   \[
   x_s=(d_s-Q)^+,
   \]
   and the cost in that state is
   \[
   200Q+350\min(x_s,100)+600\max(x_s-100,0).
   \]
   The expected cost is the probability-weighted sum over the three demand states.

7. **Code**
   ```python
   demands = [800, 1100, 1300]
   probs = [0.55, 0.30, 0.15]

   def expected_cost(q):
       cost = 200 * q
       for d, p in zip(demands, probs):
           shortage = max(0, d - q)
           borrow = min(100, shortage)
           emergency = max(0, shortage - borrow)
           cost += p * (350 * borrow + 600 * emergency)
       return cost

   best_q = min(range(max(demands) + 1), key=expected_cost)
   best_cost = expected_cost(best_q)

   print(best_q, best_cost)

   # Optional check around the optimum:
   for q in [999, 1000, 1001]:
       print(q, expected_cost(q))
   ```

   This prints:
   ```text
   1000 233750.0
   999 233820.0
   1000 233750.0
   1001 233755.0
   ```

8. **Answer**
   The pharmacy should order **1000 boxes** from its usual wholesaler at the start of the quarter. This gives a minimum expected quarterly total cost of **233,750 EUR**.

```json
{
  "objective_value": 233750,
  "objective_label": "minimum expected quarterly total cost (EUR per quarter)",
  "decision": { "order_quantity_boxes": 1000 },
  "sense": "min",
  "model_class": "single-period stochastic integer newsvendor with two-tier shortage recourse and a hard service requirement",
  "assumptions": [
    "Demand is discrete with the stated probabilities and boxes are integer-valued.",
    "The university hospital borrowing limit is exactly 100 boxes per quarter.",
    "The hospital's own van remains available, and residual shortage after the 100-box borrowing limit is supplied by the emergency distributor at 600 EUR per box in every demand state, including severe flu.",
    "Leftover boxes have zero salvage value.",
    "There are no additional holding, shortage-penalty, or administrative costs beyond those stated."
  ]
}
```