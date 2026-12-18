## 1. Timeline

1. Before the storm season begins, the cooperative chooses how many generators to buy for Nordbach and for Sudrain.
   - Known at this moment: generator purchase costs, rental cost, the six possible joint need scenarios and their probabilities, and the regulator’s 90% condition.
   - Unknown at this moment: which scenario will actually occur.
2. The storm season occurs, and the actual needs of Nordbach and Sudrain are realized.
3. After the needs are known, if a district’s need exceeds the number bought for it, the cooperative rents emergency generators by helicopter for every missing generator.
   - Known at this moment: both districts’ actual needs and the number of own generators bought before the season.

## 2. Unknowns

The uncertain quantity is the joint pair of generator needs in the coming season:
\[
(D_N,D_S)\in\{(5,4),(6,5),(4,6),(10,5),(5,10),(8,8)\}
\]
with probabilities
\[
0.50,\ 0.22,\ 0.12,\ 0.06,\ 0.06,\ 0.04
\]
respectively. The data gives the full joint scenario distribution, not independent district distributions.

## 3. Decision variables

- \(x_N\): number of Nordbach generators to buy.
  - Units: generators.
  - Domain: integer, \(x_N\ge 0\).
  - Chosen: before the storm season.
- \(x_S\): number of Sudrain generators to buy.
  - Units: generators.
  - Domain: integer, \(x_S\ge 0\).
  - Chosen: before the storm season.
- \(u_{Ns}\): rented generators needed for Nordbach in scenario \(s\).
  - Units: generators.
  - Domain: integer, \(u_{Ns}\ge 0\).
  - Chosen: after scenario \(s\) is known, effectively equal to \(\max(D_{Ns}-x_N,0)\) under cost minimization.
- \(u_{Ss}\): rented generators needed for Sudrain in scenario \(s\).
  - Units: generators.
  - Domain: integer, \(u_{Ss}\ge 0\).
  - Chosen: after scenario \(s\) is known, effectively equal to \(\max(D_{Ss}-x_S,0)\).

## 4. Requirements

- The regulator’s condition is a firm requirement:
  > “in at least 90% of storm seasons, the cooperative must be able to meet the needs of both districts at the same time with its own generators, without any rented unit.”

  This gives the chance constraint
  \[
  \Pr(D_N\le x_N\text{ and }D_S\le x_S)\ge 0.90.
  \]

- All realized shortages are covered by renting emergency generators. The text describes this as the recourse action:
  > “If a district needs more generators than it has, the cooperative rents emergency units by helicopter at 45,000 EUR per missing generator for the season.”

  The cost of these rentals is traded off against purchase cost through the objective.

- The purchase quantities must be nonnegative integers.

## 5. Objective

Minimize the expected total cost:
\[
\text{purchase cost}+\mathbb{E}[\text{rental cost}].
\]
Equivalently, minimize
\[
30000x_N+28000x_S
+\sum_s p_s\cdot 45000\left(u_{Ns}+u_{Ss}\right),
\]
where \(u_{Ns}=\max(D_{Ns}-x_N,0)\) and \(u_{Ss}=\max(D_{Ss}-x_S,0)\).

This is a minimization problem.

## 6. Model

Let scenarios be indexed by \(s=1,\dots,6\), with probability \(p_s\), Nordbach need \(d^N_s\), and Sudrain need \(d^S_s\).

\[
\min
30000x_N+28000x_S
+45000\sum_{s=1}^6 p_s\left(u^N_s+u^S_s\right)
\]

subject to
\[
u^N_s \ge d^N_s-x_N,\qquad u^N_s\ge 0,
\]
\[
u^S_s \ge d^S_s-x_S,\qquad u^S_s\ge 0,
\]
for each scenario \(s\).

For the regulator’s service constraint, introduce binary variables \(z_s\in\{0,1\}\), where \(z_s=1\) means scenario \(s\) is covered using only owned generators:
\[
d^N_s \le x_N + M(1-z_s),
\]
\[
d^S_s \le x_S + M(1-z_s),
\]
\[
\sum_{s=1}^6 p_s z_s \ge 0.90.
\]
Here \(M=10\) is large enough because the maximum need in either district is 10.

\[
x_N,x_S,u^N_s,u^S_s\in\mathbb{Z}_{\ge 0},\qquad z_s\in\{0,1\}.
\]

Evaluating the feasible cases:

- Because scenarios with probabilities \(0.50,0.22,0.12\) are each too large to exclude while still reaching 90% coverage, the bought generators must satisfy \(x_N\ge 6\) and \(x_S\ge 6\).
- After covering those, the cooperative still needs at least another \(0.06\) probability from the severe scenarios. This requires either \(x_N\ge 10\) or \(x_S\ge 10\).
- Case \(x_N\ge 10,x_S\ge 6\): the best point is \((x_N,x_S)=(10,6)\), with cost
  \[
  482{,}400.
  \]
- Case \(x_N\ge 6,x_S\ge 10\): the best point is \((x_N,x_S)=(6,10)\), with cost
  \[
  474{,}400.
  \]

At \((x_N,x_S)=(6,10)\):

- Own-generator service coverage:
  \[
  0.50+0.22+0.12+0.06=0.90.
  \]
- Purchase cost:
  \[
  30{,}000(6)+28{,}000(10)=180{,}000+280{,}000=460{,}000.
  \]
- Only Nordbach has shortages, in scenarios with \(N=10\) and \(N=8\):
  \[
  0.06(10-6)+0.04(8-6)=0.06(4)+0.04(2)=0.24+0.08=0.32
  \]
  expected rented generators.
- Expected rental cost:
  \[
  0.32\cdot 45{,}000=14{,}400.
  \]
- Expected total cost:
  \[
  460{,}000+14{,}400=474{,}400.
  \]

## 7. Code

```python
scenarios = [
    ("Mild season",             5,  4, 0.50),
    ("Northern storms",         6,  5, 0.22),
    ("Southern storms",         4,  6, 0.12),
    ("Severe northern storm",  10,  5, 0.06),
    ("Severe southern storm",   5, 10, 0.06),
    ("Twin storms",             8,  8, 0.04),
]

max_n = max(n for _, n, _, _ in scenarios)
max_s = max(s for _, _, s, _ in scenarios)

best_cost = float("inf")
best_decision = None
best_rental_units = None
best_service = None

# Buying more than the maximum possible need is never useful.
for x_n in range(max_n + 1):
    for x_s in range(max_s + 1):
        service = sum(
            p for _, n, s, p in scenarios
            if n <= x_n and s <= x_s
        )
        if service + 1e-12 < 0.90:
            continue

        expected_rental_units = sum(
            p * (max(n - x_n, 0) + max(s - x_s, 0))
            for _, n, s, p in scenarios
        )

        cost = (
            30000 * x_n
            + 28000 * x_s
            + 45000 * expected_rental_units
        )

        if cost < best_cost - 1e-9:
            best_cost = cost
            best_decision = (x_n, x_s)
            best_rental_units = expected_rental_units
            best_service = service

print("Nordbach generators:", best_decision[0])
print("Sudrain generators:", best_decision[1])
print("Service probability:", best_service)
print("Expected rented units:", best_rental_units)
print("Minimum expected total cost (EUR):", round(best_cost, 2))
```

Output:

```text
Nordbach generators: 6
Sudrain generators: 10
Service probability: 0.9
Expected rented units: 0.32
Minimum expected total cost (EUR): 474400.0
```

## 8. Answer

The cooperative should buy **6 generators for Nordbach** and **10 generators for Sudrain**. This satisfies the regulator’s 90% own-generator coverage condition exactly and minimizes expected total cost at **474,400 EUR**.

```json
{
  "objective_value": 474400,
  "objective_label": "Expected total cost in EUR (purchases plus expected emergency rentals)",
  "decision": {
    "Nordbach": 6,
    "Sudrain": 10
  },
  "sense": "min",
  "model_class": "Two-stage stochastic integer program with a joint chance/service constraint",
  "assumptions": [
    "The listed scenario probabilities are used for both the expected cost and the 90% service condition.",
    "Generators are indivisible integer units and unused purchased generators have no salvage value.",
    "Emergency rentals cover every realized shortage at 45,000 EUR per missing generator for the season."
  ]
}
```