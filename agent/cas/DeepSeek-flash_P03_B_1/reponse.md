1. Timeline  
- Before the season, in March: the operations manager chooses the number of spare rotor arms \(Q\) to order from the manufacturer at 95 EUR each. At this moment she knows the unit prices, the return credit, and the historical probability distribution of breakages. She does not know how many arms will break.  
- During the season, April–September: arms break. If stock is available, a broken arm is replaced from stock. If stock is empty, the replacement is ordered by express courier at 310 EUR. At the moment of any express order, the number of breakages so far and remaining stock are known.  
- At the end of September: any unused spare arms are returned to the manufacturer for 20 EUR each. By then the total number of breakages is known.

2. Unknowns  
The uncertain quantity is the total number of rotor arms broken in the season, \(D\). Historical data gives  
\[
P(D=2)=0.25,\qquad P(D=4)=0.50,\qquad P(D=6)=0.25.
\]
The costs and return price are deterministic.

3. Decision variables  
Let  
\[
Q \in \mathbb{Z}_{\ge 0}
\]
be the number of spare arms ordered in March, before the season starts. Its units are arms. Also define recourse quantities:
- \(E=(D-Q)^+\): number of arms bought by express during the season, in arms.
- \(R=(Q-D)^+\): number of unused arms returned at the end of the season, in arms.

4. Requirements  
- Every broken arm must be replaced. The text says “a broken arm has to be replaced from stock; if the stock is empty, the arm is ordered by express courier”. This is a firm operational requirement.  
- Stock must be used before express ordering is used: “if the stock is empty” means express is used only when no spare remains. This is firm.  
- Leftover spares are returned: “Spares left on the shelf at the end of September are returned to the manufacturer”. This is treated as a fixed salvage process with return value 20 EUR per arm.  
- The order quantity must be a nonnegative integer number of arms, as a physical requirement.  
- There is no stated budget or service-level constraint beyond replacing broken arms; the choice of \(Q\) is instead traded off against purchase, express, and return costs.

5. Objective  
Minimize the expected total seasonal cost in EUR:
\[
\mathbb{E}\left[95Q + 310(D-Q)^+ - 20(Q-D)^+\right],
\]
over the probability distribution of \(D\). The direction is minimization.

6. Model  
\[
\min_{Q\in\mathbb{Z}_{\ge 0}}
\sum_{d\in\{2,4,6\}} p_d
\left[
95Q + 310\max(d-Q,0) - 20\max(Q-d,0)
\right],
\]
where
\[
p_2=0.25,\quad p_4=0.50,\quad p_6=0.25.
\]
Since maximum demand is 6, it is sufficient to check \(Q=0,\dots,6\).

Expected costs:

| \(Q\) | Expected cost |
|---:|---:|
| 0 | 1240.0 |
| 1 | 1025.0 |
| 2 | 810.0 |
| 3 | 667.5 |
| 4 | 525.0 |
| 5 | 527.5 |
| 6 | 530.0 |

The minimum occurs at \(Q=4\).

7. Code  
```python
demand_probs = {2: 0.25, 4: 0.50, 6: 0.25}

def cost(q, d):
    order_cost = 95 * q
    express_cost = 310 * max(d - q, 0)
    return_credit = 20 * max(q - d, 0)
    return order_cost + express_cost - return_credit

def expected_cost(q):
    return sum(p * cost(q, d) for d, p in demand_probs.items())

candidate_qs = range(0, max(demand_probs) + 1)
best_q = min(candidate_qs, key=expected_cost)
best_cost = expected_cost(best_q)

print(f"Order {best_q} spare arms")
print(f"Expected cost = {best_cost:.2f} EUR")
```

Output:
```text
Order 4 spare arms
Expected cost = 525.00 EUR
```

8. Answer  
The operations manager should order 4 spare rotor arms in March. This gives the minimum expected seasonal cost of 525 EUR.

```json
{
  "objective_value": 525.0,
  "decision": { "spare_arms_ordered": 4 },
  "sense": "min",
  "model_class": "single-period discrete-demand newsvendor with salvage",
  "assumptions": [
    "Spare arms must be ordered in integer units.",
    "An arm supplied by express during a stockout costs 310 EUR instead of the normal 95 EUR purchase cost, not 95 EUR plus 310 EUR.",
    "Unused spare arms are returned for 20 EUR each, with no other holding or disposal cost.",
    "There is no initial stock, and every broken arm must be replaced during the season.",
    "The historical frequencies 0.25, 0.50, 0.25 are used as the probabilities of 2, 4, and 6 breakages."
  ]
}
```