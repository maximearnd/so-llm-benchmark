1. **Timeline**
   1. **Start of quarter, before the season is known:** The pharmacy chooses the order quantity \(Q\) from its usual wholesaler at \(200\) EUR/box. At this moment it knows the demand probabilities, costs, borrowing limit, and that strikes/emergency unavailability coincide with severe-flu quarters. It does not yet know the actual quarter type, demand, or whether a strike will occur.
   2. **Season/demand is realized:** Demand becomes known as normal \(800\), flu \(1100\), or severe flu \(1300\). If severe flu occurs, the transport strike also occurs, so the emergency distributor is unavailable. Otherwise, the emergency distributor is available.
   3. **Shortage response, borrowing:** After observing demand and available supply options, if stock is short the pharmacy may borrow up to \(100\) boxes from the university hospital at \(350\) EUR/box, using its own van. The van still runs even during the strike.
   4. **Shortage response, emergency distributor:** If a shortage remains after borrowing and the emergency distributor is available, the pharmacy buys any remaining needed boxes at \(600\) EUR/box. In a severe-flu/strike quarter, this option is unavailable. The board’s “no patient may go without” rule means all demand must be covered.
   5. **End of quarter:** Any ordered boxes left over expire and are destroyed.

2. **Unknowns**
   - Quarterly demand \(D\) is uncertain:
     \[
     D \in \{800,1100,1300\},
     \quad
     P(D=800)=0.55,\; P(D=1100)=0.30,\; P(D=1300)=0.15.
     \]
   - Strike/emergency availability is perfectly correlated with severe flu:
     - normal or flu quarter: emergency distributor available;
     - severe flu quarter: strike occurs, emergency distributor unavailable.
   - Borrowing from the university hospital is always available up to \(100\) boxes because the hospital’s own van still runs.

3. **Decision variables**
   - \(Q\): boxes ordered at the start of the quarter from the usual wholesaler.
     - Units: boxes.
     - Domain: \(Q \in \mathbb{Z}_{\ge 0}\), effectively \(Q \le 1300\) for optimality.
     - Chosen before demand and strike status are known.
   - \(B_s\): boxes borrowed from the university hospital in scenario \(s\in\{\text{normal},\text{flu},\text{severe}\}\).
     - Units: boxes.
     - Domain: \(0 \le B_s \le 100\), integer.
     - Chosen after demand is realized and after seeing the shortage.
   - \(E_s\): boxes bought from the emergency distributor in scenario \(s\).
     - Units: boxes.
     - Domain: \(E_s \ge 0\), integer, with \(E_{\text{severe}}=0\) because of the strike.
     - Chosen after borrowing, only if still short and emergency delivery is available.

4. **Requirements**
   - **No patient may go without the drug.** Firm requirement: “The hospital board is clear that no patient may go without the drug.” Thus demand must be satisfied in every scenario.
   - **Borrow limit of 100 boxes.** Firm capacity constraint: “It can borrow up to 100 boxes from the university hospital nearby.”
   - **Emergency distributor unavailable during the strike.** Firm constraint: “the emergency distributor cannot deliver during that strike.” Severe flu quarters are exactly strike quarters.
   - **Stock ordered once per quarter and leftovers expire.** Firm operational constraint: “orders its stock … once per quarter” and “Boxes left at the end of the quarter expire and are destroyed.”
   - **Cost minimisation.** This is the objective, not a constraint: “The pharmacy wants the lowest expected quarterly cost.”

5. **Objective**
   Minimise expected total quarterly cost in EUR:
   \[
   \min\; 200Q+\sum_s p_s(350B_s+600E_s).
   \]

6. **Model**
   Let
   \[
   \begin{aligned}
   d_N&=800,&p_N&=0.55,&E_N&\ge 0,\\
   d_F&=1100,&p_F&=0.30,&E_F&\ge 0,\\
   d_S&=1300,&p_S&=0.15,&E_S&=0.
   \end{aligned}
   \]
   The formulation is
   \[
   \begin{aligned}
   \min\quad & 200Q + 0.55(350B_N+600E_N)
             +0.30(350B_F+600E_F)
             +0.15(350B_S)\\
   \text{s.t.}\quad
   & Q+B_N+E_N \ge 800,\\
   & Q+B_F+E_F \ge 1100,\\
   & Q+B_S \ge 1300,\\
   & 0 \le B_N,B_F,B_S \le 100,\\
   & E_N \ge 0,\quad E_F \ge 0,\quad E_S=0,\\
   & Q,B_N,B_F,B_S,E_N,E_F \in \mathbb{Z}_{\ge 0}.
   \end{aligned}
   \]
   Feasibility in the severe scenario requires
   \[
   Q+100 \ge 1300 \implies Q \ge 1200.
   \]
   For \(1200 \le Q \le 1300\), normal and flu demand are fully covered by \(Q\), and only the severe scenario uses borrowing:
   \[
   C(Q)=200Q+0.15\cdot 350(1300-Q).
   \]
   This has slope
   \[
   200-0.15\cdot 350=200-52.5=147.5>0,
   \]
   so the minimum is at the smallest feasible value:
   \[
   Q^*=1200.
   \]
   At \(Q=1200\):
   \[
   C=200\cdot1200+0.15\cdot350(100)
    =240000+5250
    =245250\text{ EUR}.
   \]

7. **Code**
   ```python
   demands = [
       (800, 0.55, True),    # normal; emergency available
       (1100, 0.30, True),   # flu; emergency available
       (1300, 0.15, False),  # severe flu + strike; no emergency distributor
   ]

   c_order = 200
   c_borrow = 350
   c_emergency = 600
   borrow_cap = 100

   def expected_cost(Q):
       total = c_order * Q
       for d, p, emergency_available in demands:
           shortage = max(0, d - Q)
           borrowed = min(shortage, borrow_cap)
           remaining = shortage - borrowed

           if remaining > 0 and not emergency_available:
               return None  # infeasible: patients would go without drug

           emergency = remaining if emergency_available else 0
           total += p * (c_borrow * borrowed + c_emergency * emergency)
       return total

   max_Q = max(d for d, _, _ in demands)
   best = None

   for Q in range(max_Q + 1):
       cost = expected_cost(Q)
       if cost is not None and (best is None or cost < best[1]):
           best = (Q, cost)

   print("order_boxes =", best[0])
   print("expected_cost_EUR =", best[1])
   ```

   This prints:
   ```text
   order_boxes = 1200
   expected_cost_EUR = 245250.0
   ```

8. **Answer**
   The pharmacy should order **1200 boxes** for the quarter. This is the smallest order that, even in a severe-flu/strike quarter, can satisfy demand by borrowing the maximum 100 boxes from the university hospital. Ordering 1300 would avoid those borrowings but costs more in expectation, because the extra 100 boxes cost 20,000 EUR for sure, while they save only \(0.15\cdot 350\cdot 100=5,250\) EUR in expected borrowing cost.

```json
{
  "objective_value": 245250,
  "objective_label": "expected total quarterly cost in EUR",
  "decision": { "order_boxes": 1200 },
  "sense": "min",
  "model_class": "two-stage stochastic integer linear program with borrowing capacity and correlated emergency-supply disruption",
  "assumptions": [
    "The order quantity is chosen before the quarter's epidemic intensity and strike status are known.",
    "The pharmacy starts each quarter with no usable inventory from prior quarters; leftover boxes have zero salvage value and no disposal cost is specified.",
    "Boxes are ordered and borrowed/emergency-purchased in whole-number units.",
    "Severe flu occurs exactly when the transport strike occurs, so the emergency distributor is unavailable exactly in the severe-flu scenario.",
    "The university hospital borrowing option up to 100 boxes remains available during a strike because the hospital's own van still runs.",
    "The board's rule that no patient may go without the drug is a hard feasibility constraint, not a soft penalty."
  ]
}
```