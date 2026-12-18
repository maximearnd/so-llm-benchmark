### 1. Timeline
- **Before sales:** The operator chooses \(N\), the number of tickets to put on sale. At this moment, the historical no-show distribution is known, but the actual number of no-shows \(X\) for this train is unknown.
- **Sales:** Exactly \(N\) tickets are sold (the train always sells out). Ticket revenue is collected.
- **Departure:** The actual number of no-shows \(X\) is realized. The number of passengers who show up is \(N - X\).
- **Boarding:** Up to 312 passengers board. If \(N - X > 312\), the excess \(N - X - 312\) passengers are turned away.
- **Costs:** The operator incurs a cost of \(240\) EUR for each turned-away passenger.
- **Profit realized:** Net profit is revenue from tickets sold minus overbooking costs.

### 2. Unknowns
- The only uncertain quantity is \(X\), the number of no-shows among the \(N\) ticket holders.
- Historical data gives the distribution of \(X\) on a fully sold train:
  \[
  P(X=8)=0.10,\ P(X=14)=0.15,\ P(X=19)=0.20,\ P(X=23)=0.20,\ P(X=28)=0.15,\ P(X=33)=0.12,\ P(X=41)=0.08.
  \]
- The expected number of no-shows is:
  \[
  E[X] = 8(0.10)+14(0.15)+19(0.20)+23(0.20)+28(0.15)+33(0.12)+41(0.08)=22.74.
  \]

### 3. Decision Variables
- **\(N\)**: number of tickets put on sale.
  - Units: tickets (integer).
  - Domain: \(N \ge 0\) (optimal will be \(N \ge 312\)).
  - Chosen before sales and before \(X\) is observed.

### 4. Requirements
- **Capacity:** There are 312 berths. This is a physical firm requirement for boarding, but overbooking means more tickets may be sold. Quote: “has 312 berths”.
- **Overbooking cost:** If more passengers turn up than berths, the excess are rebooked, housed, and compensated at 240 EUR each. This is a firm cost consequence. Quote: “the whole package costs the operator 240 EUR per passenger turned away”.
- **Train always sells out:** Exactly \(N\) tickets are sold. Quote: “this train always sells out” and “knowing it will be reached”.
- **Revenue:** 89 EUR per ticket sold. Quote: “sells tickets in advance at 89 EUR”.
- No other explicit constraints are given.

### 5. Objective
Maximize expected net profit. Direction: **maximize**.
Assuming no-shows are non-refundable (standard overbooking model):
\[
\text{Profit}(N) = 89N - 240 \cdot E\left[(N - X - 312)^+\right],
\]
where \((a)^+ = \max(a,0)\).

### 6. Model
Let \(X\) be a discrete random variable with the given probabilities.
\[
\begin{aligned}
\max_{N \in \mathbb{Z}, N \ge 312} \quad & 89N - 240 \sum_{x} p_x \max(0, N - x - 312) \\
\text{s.t.} \quad & N \ge 312.
\end{aligned}
\]
The optimal \(N\) can be found by marginal analysis: increase \(N\) while
\[
P(X < N - 312) < \frac{89}{240} \approx 0.370833.
\]
Checking the CDF:
- \(P(X < 19) = P(X \le 14) = 0.10 + 0.15 = 0.25 < 0.370833\)
- \(P(X < 20) = P(X \le 19) = 0.25 + 0.20 = 0.45 > 0.370833\)

Thus the optimal overbooking level is \(N - 312 = 19\), so \(N = 331\).

### 7. Code
```python
x_vals = [8, 14, 19, 23, 28, 33, 41]
probs = [0.10, 0.15, 0.20, 0.20, 0.15, 0.12, 0.08]
capacity = 312
fare = 89
bump_cost = 240

best_N = None
best_profit = -float('inf')

for N in range(312, 400):
    expected_cost = sum(p * max(0, N - x - capacity) for x, p in zip(x_vals, probs)) * bump_cost
    profit = fare * N - expected_cost
    if profit > best_profit:
        best_profit = profit
        best_N = N

print(best_N, best_profit)
```
Output:
```
331 29015.0
```

### 8. Answer
The operator should put **331 tickets** on sale. The expected net profit is **29,015 EUR** (assuming no-shows are non-refundable and the given no-show distribution applies to the total tickets sold).

```json
{
  "objective_value": 29015,
  "decision": { "tickets_on_sale": 331 },
  "sense": "max",
  "model_class": "stochastic overbooking / newsvendor",
  "assumptions": [
    "No-shows are non-refundable; ticket revenue is earned for every ticket sold.",
    "The given no-show distribution applies to the total number of tickets sold, independent of the overbooking level."
  ]
}
```