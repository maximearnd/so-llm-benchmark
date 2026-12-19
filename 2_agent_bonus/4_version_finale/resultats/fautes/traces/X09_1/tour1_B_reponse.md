1. **Timeline**
   1. Before the quarter begins, the pharmacy chooses the order quantity from the usual wholesaler. At this moment it knows the prices, the demand distribution, the borrowing/emergency rules, the zero salvage value of leftovers, and the no-patient-without-drug requirement. It does **not** know the season or realized demand.
   2. The ordered boxes arrive.
   3. During the quarter, demand is realized. Given the order quantity and the realized demand, the pharmacy decides how many boxes to borrow from the university hospital and, if needed, how many to obtain from the emergency distributor.
   4. At the end of the quarter, any leftover boxes expire and are destroyed.

2. **Unknowns**
   - Demand \(D\) is uncertain:
     \[
     P(D=800)=0.55,\quad P(D=1100)=0.30,\quad P(D=1300)=0.15.
     \]
   - The shortage quantities and hence the borrowing/emergency purchase quantities are uncertain before demand is realized, because they depend on \(D\).

3. **Decision variables**
   - \(Q\): number of boxes ordered from the usual wholesaler before the quarter. Units: boxes. Domain: \(Q\in\mathbb Z_{\ge 0}\). Chosen before demand is known.
   - \(B_s\): number of boxes borrowed from the university hospital in demand scenario \(s\). Units: boxes. Domain: \(0\le B_s\le 100\), integer. Chosen after demand scenario is known.
   - \(E_s\): number of boxes bought from the emergency distributor in demand scenario \(s\). Units: boxes. Domain: \(E_s\in\mathbb Z_{\ge 0}\). Chosen after demand scenario is known.

4. **Requirements**
   - Order once per quarter from the usual wholesaler at 200 EUR/box. This is part of the cost structure.
   - Leftover boxes expire and are destroyed: “Boxes left at the end of the quarter expire and are destroyed.” This is a firm rule; salvage value is zero.
   - Borrow up to 100 boxes at 350 EUR/box: “borrow up to 100 boxes... at 350 EUR per box.” This is a firm capacity limit and cost.
   - Beyond that, use the emergency distributor at 600 EUR/box: “Beyond that, an emergency distributor delivers any quantity within 24 hours at 600 EUR per box.” This is a recourse option and cost.
   - No patient may go without the drug: “The hospital board is clear that no patient may go without the drug.” This is a firm requirement, modelled as all demand being covered by stock plus borrowing plus emergency supply.
   - In my reading of the shortage model, a severe-flu-quarter shortage is treated like the other quarters for recourse: beyond the 100-box van/borrowing capacity, emergency supply is available at 600 EUR/box. This keeps the no-patient-without-drug requirement satisfied by costly emergency supply rather than making the problem infeasible.
   - Minimize expected cost: “The pharmacy wants the lowest expected quarterly cost.” This is the objective, to be traded off against recourse costs.

5. **Objective**
   Minimize the expected total quarterly cost, measured in EUR:
   \[
   \min \; 200Q+\sum_s p_s\left(350B_s+600E_s\right).
   \]
   The direction is **minimization**.

6. **Model**
   Let scenarios be indexed by \(s\), with demand \(d_s\) and probability \(p_s\):
   \[
   (d_s,p_s)\in\{(800,0.55),(1100,0.30),(1300,0.15)\}.
   \]
   The optimization model is
   \[
   \begin{aligned}
   \min\quad &200Q+\sum_s p_s(350B_s+600E_s)\\
   \text{s.t.}\quad
   &Q+B_s+E_s\ge d_s && \forall s,\\
   &0\le B_s\le 100 && \forall s,\\
   &Q\in\mathbb Z_{\ge0},\quad B_s,E_s\in\mathbb Z_{\ge0} && \forall s.
   \end{aligned}
   \]
   Because borrowing is cheaper than emergency supply, the optimal recourse for a given \(Q\) and demand \(d_s\) is
   \[
   B_s=\min(\max(d_s-Q,0),100),\qquad
   E_s=\max(d_s-Q-100,0).
   \]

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

   for Q in range(0, max(ds) + 1):
       expected_cost = c_order * Q

       for d, p in zip(ds, ps):
           shortage = max(0, d - Q)
           borrow = min(shortage, borrow_cap)
           emergency = max(0, shortage - borrow_cap)
           expected_cost += p * (c_borrow * borrow + c_emergency * emergency)

       if expected_cost < best_cost - 1e-9:
           best_cost = expected_cost
           best_Q = Q

   print("Q* (boxes) =", best_Q)
   print("Expected quarterly cost (EUR) =", best_cost)
   ```

   This prints:
   ```text
   Q* (boxes) = 1000
   Expected quarterly cost (EUR) = 233750.0
   ```

8. **Answer**
   The pharmacy should order **1000 boxes** for the quarter. At this quantity:
   - normal quarter: no shortage;
   - flu quarter: borrow 100 boxes;
   - severe flu quarter: borrow 100 boxes and obtain 200 boxes from the emergency distributor.
   The minimum expected quarterly cost is **233,750 EUR**.

```json
{
  "objective_value": 233750,
  "objective_label": "minimum expected quarterly cost in EUR",
  "decision": { "order_quantity_boxes": 1000 },
  "sense": "min",
  "model_class": "single-period stochastic inventory problem with two-tier emergency recourse and integer order quantity",
  "assumptions": [
    "Boxes are indivisible, so the order and recourse quantities are nonnegative integers.",
    "Leftover boxes have zero salvage value and are destroyed.",
    "For any shortage, up to 100 boxes are borrowed first at 350 EUR per box, then any remaining shortfall is supplied by the emergency distributor at 600 EUR per box.",
    "For this optimization I treat a severe flu quarter like the other quarters for shortage recourse: beyond the 100-box van/borrowing capacity, emergency supply is available at 600 EUR per box, satisfying the no-patient-without-drug requirement at a cost.",
    "Demand is realized before the borrowing and emergency-supply decisions are made."
  ]
}
```