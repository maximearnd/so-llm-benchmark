1. **Timeline**
   1. Before the quarter, the pharmacy chooses the order quantity \(Q\) from the usual wholesaler at 200 EUR/box. At this point the season/demand is unknown.
   2. The quarter’s demand scenario is realized.
   3. If there is a shortage, the pharmacy may borrow up to 100 boxes from the university hospital using its own van at 350 EUR/box.
   4. In normal and flu quarters, any remaining shortage can be supplied by the emergency distributor at 600 EUR/box.
   5. In severe flu quarters, the emergency distributor cannot deliver because of the transport strike. Only the original order plus up to 100 borrowed boxes can cover demand.
   6. At quarter end, leftover boxes expire worthless.

2. **Unknowns**
   \[
   P(D=800)=0.55,\qquad P(D=1100)=0.30,\qquad P(D=1300)=0.15.
   \]
   The severe-demand scenario of 1300 boxes coincides with the strike, so emergency supply is unavailable in that state.

3. **Decision variables**
   - \(Q\): boxes ordered before the quarter, integer, \(Q\ge 0\).
   - \(B_s\): boxes borrowed in demand scenario \(s\), integer, \(0\le B_s\le 100\).
   - \(E_s\): boxes bought from the emergency distributor in scenario \(s\), integer, \(E_s\ge 0\), with \(E_{\text{severe}}=0\) because of the strike.

4. **Requirements**
   - “No patient may go without the drug”: hard coverage requirement in every demand scenario.
   - “Severe flu quarters are exactly the quarters in which ... the emergency distributor cannot deliver during that strike. The hospital’s van still runs”: this is a hard restriction, so in the severe scenario \(E_{\text{severe}}=0\).
   - Borrowing is limited to 100 boxes at 350 EUR/box.
   - Leftovers are destroyed, so there is no salvage value.
   - The objective is to minimize expected cost.

5. **Objective**
   Minimize expected quarterly cost in EUR:
   \[
   \min\;200Q+\sum_s p_s\left(350B_s+600E_s\right).
   \]

6. **Model**
   Let
   \[
   (d_s,p_s)\in\{(800,0.55),(1100,0.30),(1300,0.15)\}.
   \]
   Then
   \[
   \begin{aligned}
   \min\quad &200Q+\sum_s p_s(350B_s+600E_s)\\
   \text{s.t.}\quad
   &Q+B_s+E_s\ge d_s && \forall s,\\
   &0\le B_s\le 100 && \forall s,\\
   &E_{\text{severe}}=0,\\
   &Q,B_s,E_s\in\mathbb Z_{\ge0}.
   \end{aligned}
   \]
   In the severe scenario, the constraint becomes
   \[
   Q+B_{\text{severe}}\ge1300,\qquad 0\le B_{\text{severe}}\le100,
   \]
   so feasibility of the hard no-patient-without-drug requirement implies
   \[
   Q\ge 1300-100=1200.
   \]
   For \(Q=1200\), the severe shortage is 100 boxes, covered by borrowing. The expected cost is
   \[
   200(1200)+0.15(350\cdot100)=240000+5250=245250.
   \]
   Any \(Q>1200\) lowers borrowing in the severe state by 350 EUR per box but costs 200 EUR per box unconditionally; the net expected marginal cost of increasing \(Q\) above 1200 is positive, so \(Q=1200\) is optimal.

7. **Code**
   ```python
   ds = [800, 1100, 1300]
   ps = [0.55, 0.30, 0.15]
   c_order = 200
   c_borrow = 350
   c_emergency = 600
   borrow_cap = 100

   best_Q = None
   best_cost = float("inf")

   for Q in range(0, 1401):
       expected_cost = c_order * Q
       feasible = True

       for d, p in zip(ds, ps):
           shortage = max(0, d - Q)

           if d == 1300:  # severe flu: emergency distributor unavailable
               if shortage > borrow_cap:
                   feasible = False
                   break
               borrow = shortage
               emergency = 0
           else:
               borrow = min(shortage, borrow_cap)
               emergency = shortage - borrow

           expected_cost += p * (c_borrow * borrow + c_emergency * emergency)

       if feasible and expected_cost < best_cost - 1e-9:
           best_cost = expected_cost
           best_Q = Q

   print("Q* (boxes) =", best_Q)
   print("Expected quarterly cost (EUR) =", best_cost)
   ```

   Output:
   ```text
   Q* (boxes) = 1200
   Expected quarterly cost (EUR) = 245250.0
   ```

8. **Answer**
   The pharmacy should order **1200 boxes**. This covers the severe-flu case with up to 100 borrowed boxes, since the emergency distributor is unavailable during the strike. The minimum expected quarterly cost is **245,250 EUR**.

```json
{
  "objective_value": 245250,
  "objective_label": "minimum expected quarterly cost in EUR",
  "decision": { "order_quantity_boxes": 1200 },
  "sense": "min",
  "model_class": "single-period stochastic inventory problem with borrowing capacity and strike-unavailable emergency recourse in the severe state",
  "assumptions": [
    "Boxes are indivisible, so order and recourse quantities are nonnegative integers.",
    "Leftover boxes have zero salvage value and are destroyed.",
    "In normal and flu quarters, up to 100 boxes can be borrowed first at 350 EUR per box and any further shortage can be bought from the emergency distributor at 600 EUR per box.",
    "In the severe flu quarter, the emergency distributor is unavailable because of the transport strike; only the original order plus up to 100 borrowed boxes can satisfy demand.",
    "The no-patient-without-drug requirement is a hard constraint in every demand scenario.",
    "Demand is realized before borrowing and emergency-purchase decisions are made."
  ]
}
```