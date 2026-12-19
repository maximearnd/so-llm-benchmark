1. **Timeline**
   - Before the quarter starts, the pharmacy chooses the order quantity \(Q\) from the usual wholesaler at 200 EUR/box. At that moment, quarterly demand is unknown; only its probability distribution and the shortage-cost rules are known.
   - During the quarter, demand \(D\) is realized.
   - If \(D\le Q\), demand is met from stock; any leftover boxes expire and are destroyed after the quarter.
   - If \(D>Q\), the shortage is \(S=D-Q\). The pharmacy first borrows up to 100 boxes at 350 EUR/box, using its own van. Any residual shortage beyond 100 boxes is bought from the emergency distributor at 600 EUR/box.
   - In my reading, the residual emergency recourse at 600 EUR/box applies for any shortage not covered by the van, so the no-patient-without-drug requirement is always satisfiable through borrowing plus emergency supply.

2. **Unknowns**
   - Demand \(D\) is uncertain:
     \[
     D=
     \begin{cases}
     800, & \text{normal quarter, probability }0.55,\\
     1100, & \text{flu quarter, probability }0.30,\\
     1300, & \text{severe flu quarter, probability }0.15.
     \end{cases}
     \]
   - The quarter type is unknown when the order is placed.

3. **Decision variables**
   - \(Q\): number of boxes ordered from the usual wholesaler. Unit: boxes. Domain: nonnegative integer. Chosen before demand is known.
   - For each demand state \(s\), recourse variables:
     - \(b_s\): boxes borrowed from the university hospital after demand is known. Unit: boxes. Domain: \(0\le b_s\le 100\), integer. Chosen after shortage is observed.
     - \(e_s\): boxes obtained from the emergency distributor after demand is known. Unit: boxes. Domain: nonnegative integer. Chosen after shortage is observed.

4. **Requirements**
   - No patient may go without the drug: firm requirement. Quote: “no patient may go without the drug.” This is enforced by
     \[
     Q+b_s+e_s\ge D_s
     \]
     for every demand state \(s\).
   - Borrowing is limited to 100 boxes: firm requirement. Quote: “up to 100 boxes.” Thus \(0\le b_s\le 100\).
   - The order is placed once per quarter, before demand is known.
   - Leftover boxes expire and are destroyed: firm physical constraint. Quote: “expire and are destroyed.” There is no salvage value in the objective.
   - Cost is to be traded off: the objective is the “lowest expected quarterly cost.”

5. **Objective**
   - Minimize expected total quarterly cost, consisting of purchase cost plus expected borrowing and emergency-supply cost:
     \[
     \min \; 200Q+\mathbb E[350b+600e].
     \]

6. **Model**
   Let the demand states be \(s\in\{N,F,S\}\), with demands \(d_N=800,d_F=1100,d_S=1300\) and probabilities \(p_N=0.55,p_F=0.30,p_S=0.15\).

   \[
   \begin{aligned}
   \min \quad & 200Q+\sum_{s} p_s(350b_s+600e_s)\\
   \text{s.t.}\quad
   & Q+b_s+e_s\ge d_s, && \forall s,\\
   & 0\le b_s\le 100, && \forall s,\\
   & e_s\ge 0, && \forall s,\\
   & Q,b_s,e_s\in\mathbb Z_+, && \forall s.
   \end{aligned}
   \]

   Because borrowing at 350 EUR is cheaper than emergency supply at 600 EUR, for a given \(Q\) and realized demand \(D_s\), the optimal recourse is
   \[
   b_s=\min\bigl((d_s-Q)^+,100\bigr),\qquad
   e_s=\max\bigl(d_s-Q-100,0\bigr).
   \]

   Check the marginal cost of increasing \(Q\). Increasing \(Q\) by one box costs 200 EUR. It saves 600 EUR for any state with shortage above 100, and saves 350 EUR for any state with shortage between 1 and 100. At \(Q=999\), increasing to 1000 saves \(600(0.30+0.15)=270\) EUR, for a net change of \(200-270=-70\), so cost falls. At \(Q=1000\), increasing to 1001 saves \(600(0.15)+350(0.30)=90+105=195\) EUR, for a net change of \(200-195=+5\), so cost rises. Thus \(Q=1000\) is optimal.

   At \(Q=1000\):
   \[
   \begin{aligned}
   \text{purchase cost} &=200(1000)=200{,}000,\\
   \text{expected normal shortage cost} &=0,\\
   \text{expected flu shortage cost} &=0.30(100\cdot350)=10{,}500,\\
   \text{expected severe shortage cost} &=0.15(100\cdot350+200\cdot600)\\
   &=0.15(35{,}000+120{,}000)=23{,}250.
   \end{aligned}
   \]
   Total expected quarterly cost:
   \[
   200{,}000+10{,}500+23{,}250=233{,}750\text{ EUR}.
   \]

7. **Code**
```python
states = [
    ("normal", 800, 0.55),
    ("flu", 1100, 0.30),
    ("severe", 1300, 0.15),
]
BORROW_LIMIT = 100

def expected_cost(Q):
    total = 200 * Q
    for name, demand, prob in states:
        shortage = max(demand - Q, 0)
        borrowed = min(shortage, BORROW_LIMIT)
        emergency = max(shortage - BORROW_LIMIT, 0)
        total += prob * (350 * borrowed + 600 * emergency)
    return total

best_cost, best_Q = min((expected_cost(Q), Q) for Q in range(0, 2001))
print(f"Optimal order quantity: {best_Q} boxes")
print(f"Minimum expected quarterly cost: EUR {best_cost:.2f}")
```

8. **Answer**
   The pharmacy should order **1,000 boxes** for the quarter. The minimum expected quarterly cost is **233,750 EUR**.

```json
{
  "objective_value": 233750,
  "objective_label": "expected quarterly cost in EUR",
  "decision": { "order_quantity_boxes": 1000 },
  "sense": "min",
  "model_class": "single-period stochastic inventory model with two-tier emergency shortage costs",
  "assumptions": [
    "Boxes are ordered in integer units and recourse quantities are also integer box counts.",
    "Demand is realized after the quarterly order is placed; the pharmacy cannot revise the usual order during the quarter.",
    "The first 100 boxes of any shortage are obtained by borrowing at 350 EUR per box, and any remaining shortage is obtained through the 600 EUR per box emergency recourse in all demand states.",
    "Expired leftover boxes have zero salvage value and no additional disposal cost beyond the lost purchase cost.",
    "The hospital's no-patient-without-drug requirement is a hard constraint, satisfied using borrowing plus emergency supply when stock is insufficient."
  ]
}
```