**1. Timeline**
- Before the storm season, the cooperative chooses how many generators to buy for Nordbach and Sudrain. At this point it knows the scenarios, probabilities, costs, and regulator condition, but not which scenario will occur.
- The season occurs, and the actual generator needs in both districts become known.
- If either district has too few owned generators, the cooperative rents the missing generators for that season.
- Costs are paid: purchase costs before the season, rental costs after demand is known.

**2. Unknowns**
The future scenario is uncertain. The six scenarios, with probabilities, determine joint Nordbach/Sudrain demand:
- Mild: \((5,4)\), probability \(0.50\)
- Northern storms: \((6,5)\), probability \(0.22\)
- Southern storms: \((4,6)\), probability \(0.12\)
- Severe northern: \((10,5)\), probability \(0.06\)
- Severe southern: \((5,10)\), probability \(0.06\)
- Twin storms: \((8,8)\), probability \(0.04\)

**3. Decision variables**
- \(N\): Nordbach generators purchased before the season. Integer \(N\ge 0\).
- \(S\): Sudrain generators purchased before the season. Integer \(S\ge 0\).
- \(R^N_\omega\): Nordbach generators rented after scenario \(\omega\) is known. Integer \(R^N_\omega\ge 0\).
- \(R^S_\omega\): Sudrain generators rented after scenario \(\omega\) is known. Integer \(R^S_\omega\ge 0\).
- \(y_\omega\in\{0,1\}\): whether scenario \(\omega\) can be met without rentals by owned generators in both districts.

**4. Requirements**
- Meet demand in every scenario using owned plus rented generators. This is a firm operational requirement.
- The regulator condition is firm: “in at least 90% of storm seasons, the cooperative must be able to meet the needs of both districts at the same time with its own generators, without any rented unit.” This means joint coverage of both districts in the same season must have probability at least \(0.90\).
- Generators cannot be shared between districts: “the roads between the districts are closed during storms, so a generator placed in one district cannot help the other.”
- The cost objective is to minimize expected total purchase plus rental cost: “wants the lowest expected total cost (purchases plus rentals).”

**5. Objective**
Minimize expected total cost in EUR:
\[
30000N+28000S
+45000\sum_\omega p_\omega\left(R^N_\omega+R^S_\omega\right).
\]

**6. Model**
\[
\begin{aligned}
\min\quad
&30000N+28000S
+45000\sum_\omega p_\omega\left(R^N_\omega+R^S_\omega\right)\\
\text{s.t.}\quad
&N+R^N_\omega\ge d^N_\omega &&\forall \omega,\\
&S+R^S_\omega\ge d^S_\omega &&\forall \omega,\\
&N\ge d^N_\omega y_\omega &&\forall \omega,\\
&S\ge d^S_\omega y_\omega &&\forall \omega,\\
&\sum_\omega p_\omega y_\omega\ge 0.90,\\
&N,S\in\mathbb Z_{\ge 0},\quad
R^N_\omega,R^S_\omega\in\mathbb Z_{\ge 0},\quad
y_\omega\in\{0,1\}.
\end{aligned}
\]

Because rentals cost positive amounts, the optimal rentals satisfy
\[
R^N_\omega=\max(d^N_\omega-N,0),\qquad
R^S_\omega=\max(d^S_\omega-S,0).
\]

**7. Code**
```python
scenarios = [
    (5, 4, 0.50),   # Mild
    (6, 5, 0.22),   # Northern storms
    (4, 6, 0.12),   # Southern storms
    (10, 5, 0.06),  # Severe northern
    (5, 10, 0.06),  # Severe southern
    (8, 8, 0.04),   # Twin storms
]

cost_N = 30000
cost_S = 28000
rental_cost = 45000
alpha = 0.90

max_N = max(dn for dn, ds, p in scenarios)
max_S = max(ds for dn, ds, p in scenarios)

best = None

for N in range(max_N + 1):
    for S in range(max_S + 1):
        coverage = sum(
            p for dn, ds, p in scenarios
            if N >= dn and S >= ds
        )

        if coverage + 1e-12 < alpha:
            continue

        expected_rental = 0.0
        for dn, ds, p in scenarios:
            missing_N = max(dn - N, 0)
            missing_S = max(ds - S, 0)
            expected_rental += p * rental_cost * (missing_N + missing_S)

        total_cost = cost_N * N + cost_S * S + expected_rental

        if best is None or total_cost < best["total_cost"] - 1e-9:
            best = {
                "N": N,
                "S": S,
                "coverage": coverage,
                "expected_rental": expected_rental,
                "total_cost": total_cost,
            }

print(best)
```

The optimal solution is:
- Buy \(N=6\) Nordbach generators.
- Buy \(S=10\) Sudrain generators.
- Covered scenarios: Mild, Northern storms, Southern storms, and Severe southern storm, with total probability
  \[
  0.50+0.22+0.12+0.06=0.90.
  \]
- Purchase cost:
  \[
  6(30000)+10(28000)=180000+280000=460000.
  \]
- Expected rentals: Nordbach is short only in Severe northern and Twin storms:
  \[
  45000\big[(10-6)(0.06)+(8-6)(0.04)\big]
  =45000(0.24+0.08)=14400.
  \]
- Minimum expected total cost:
  \[
  460000+14400=474400.
  \]

**8. Answer**
The cooperative should buy **6 generators for Nordbach** and **10 generators for Sudrain**. The minimum expected total cost is **474,400 EUR**.

{
  "objective_value": 474400,
  "objective_label": "minimum expected total cost in EUR",
  "decision": {
    "Nordbach_generators": 6,
    "Sudrain_generators": 10
  },
  "sense": "min",
  "model_class": "stochastic integer programming with a joint chance constraint",
  "assumptions": [
    "The regulator's 90% condition is interpreted jointly across both districts: in at least 90% of seasons, both districts' needs can be met simultaneously using only owned generators.",
    "Emergency rentals are chosen after the season's demand scenario is known and cost 45,000 EUR per missing generator.",
    "Generators are indivisible integer units.",
    "Purchased generators have no salvage value and cannot be shared between districts during storms.",
    "A coverage probability of exactly 0.90 satisfies the licence condition."
  ]
}