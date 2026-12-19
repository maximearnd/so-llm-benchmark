1. **Timeline**
   - Before the season, the cooperative chooses how many generators to purchase for Nordbach and Sudrain. At that point it knows the six scenarios, their probabilities, all costs, and the regulator’s condition, but not which scenario will occur.
   - The winter season occurs, revealing the generator requirements in both districts simultaneously.
   - If either district has too few owned generators, the cooperative rents the missing generators by helicopter for that season.
   - Purchases are paid before the season and rentals after actual demand is known.

2. **Unknowns**
   The scenario is uncertain. Its six possible joint outcomes and probabilities are:
   \[
   (5,4):0.50,\ (6,5):0.22,\ (4,6):0.12,\ (10,5):0.06,\ (5,10):0.06,\ (8,8):0.04.
   \]
   The two district requirements are uncertain jointly, not independently.

3. **Decision variables**
   - \(N\): generators purchased for Nordbach before the season. Unit: generators. Domain: integer \(N\ge 0\).
   - \(S\): generators purchased for Sudrain before the season. Unit: generators. Domain: integer \(S\ge 0\).
   - \(R^N_\omega\): Nordbach emergency generators rented in scenario \(\omega\), after the scenario is known. Domain: integer \(R^N_\omega\ge 0\).
   - \(R^S_\omega\): Sudrain emergency generators rented in scenario \(\omega\), after the scenario is known. Domain: integer \(R^S_\omega\ge 0\).
   - \(z_\omega\in\{0,1\}\): equals 1 if both districts can be served from owned generators in scenario \(\omega\).

4. **Requirements**
   - Demand must be met in every scenario:
     \[
     N+R^N_\omega\ge d^N_\omega,\qquad S+R^S_\omega\ge d^S_\omega.
     \]
     This is a firm operational requirement.
   - The regulator’s condition is a firm licence requirement: “in at least 90% of storm seasons, the cooperative must be able to meet the needs of both districts at the same time with its own generators, without any rented unit.” Therefore the same scenario must have both districts covered:
     \[
     \Pr\!\left(N\ge d^N_\omega\ \text{and}\ S\ge d^S_\omega\right)\ge 0.90.
     \]
     It is not enough for each district to meet 90% separately.
   - Generators cannot be shared between districts because the roads are closed during storms.
   - Cost is to be optimized, not constrained: “the lowest expected total cost (purchases plus rentals).”

5. **Objective**
   Minimize expected total cost in EUR:
   \[
   30000N+28000S+
   45000\sum_\omega p_\omega\left(R^N_\omega+R^S_\omega\right).
   \]

6. **Model**
   \[
   \begin{aligned}
   \min\quad
   &30000N+28000S
   +45000\sum_\omega p_\omega\left(R^N_\omega+R^S_\omega\right)\\
   \text{s.t.}\quad
   &N+R^N_\omega\ge d^N_\omega &&\forall\omega,\\
   &S+R^S_\omega\ge d^S_\omega &&\forall\omega,\\
   &N\ge d^N_\omega-(1-z_\omega)M,\quad
     S\ge d^S_\omega-(1-z_\omega)M &&\forall\omega,\\
   &\sum_\omega p_\omega z_\omega\ge 0.90,\\
   &N,S,R^N_\omega,R^S_\omega\in\mathbb Z_{\ge0},\qquad
     z_\omega\in\{0,1\},
   \end{aligned}
   \]
   where \(M\) is a sufficiently large constant, for example \(M=10\).

   Because rental costs are positive, an equivalent and simpler formulation uses
   \[
   R^N_\omega=\max(d^N_\omega-N,0),\qquad
   R^S_\omega=\max(d^S_\omega-S,0),
   \]
   and applies the coverage condition directly to the joint event
   \[
   \sum_{\omega:\,N\ge d^N_\omega\ \text{and}\ S\ge d^S_\omega}p_\omega\ge0.90.
   \]

   The baseline scenarios that must be covered are the mild season, northern storms, and southern storms, with total probability \(0.50+0.22+0.12=0.84\). Covering either severe northern storm or severe southern storm adds \(0.06\), giving exactly \(0.90\). Covering only twin storms adds \(0.04\), which is insufficient. Thus any feasible solution must have \(N\ge10\) or \(S\ge10\), together with \(N\ge6\) and \(S\ge6\). Buying \(S=10\) satisfies coverage more cheaply than buying \(N=10\), because a Sudrain generator costs less. With \(S=10\), the best Nordbach purchase is \(N=6\): extra generators cost more than the expected rental reduction they provide.

7. **Code**
```python
scenarios = [
    # name, Nordbach demand, Sudrain demand, probability
    ("Mild season",             5,  4, 0.50),
    ("Northern storms",         6,  5, 0.22),
    ("Southern storms",         4,  6, 0.12),
    ("Severe northern storm",  10,  5, 0.06),
    ("Severe southern storm",   5, 10, 0.06),
    ("Twin storms",             8,  8, 0.04),
]

cost_N = 30000
cost_S = 28000
rental_cost = 45000
alpha = 0.90

max_N = max(dn for _, dn, _, _ in scenarios)
max_S = max(ds for _, _, ds, _ in scenarios)

best = None

for N in range(max_N + 1):
    for S in range(max_S + 1):
        # Joint coverage: the same scenario must have both districts covered.
        joint_coverage = sum(
            p for _, dn, ds, p in scenarios
            if N >= dn and S >= ds
        )

        if joint_coverage + 1e-12 < alpha:
            continue

        expected_rental_cost = 0.0
        for _, dn, ds, p in scenarios:
            missing_N = max(dn - N, 0)
            missing_S = max(ds - S, 0)
            expected_rental_cost += (
                p * rental_cost * (missing_N + missing_S)
            )

        total_cost = (
            cost_N * N
            + cost_S * S
            + expected_rental_cost
        )

        if best is None or total_cost < best["total_cost"] - 1e-9:
            best = {
                "total_cost": total_cost,
                "N": N,
                "S": S,
                "joint_coverage": joint_coverage,
                "expected_rental_cost": expected_rental_cost,
            }

print("Nordbach generators:", best["N"])
print("Sudrain generators: ", best["S"])
print("Joint coverage:     ", best["joint_coverage"])
print("Expected rental EUR:", best["expected_rental_cost"])
print("Expected total EUR: ", best["total_cost"])
```

The solution is \(N=6\), \(S=10\). It covers mild, northern, southern, and severe southern scenarios, for joint coverage probability
\[
0.50+0.22+0.12+0.06=0.90.
\]
Purchase cost is
\[
6(30000)+10(28000)=460000\text{ EUR}.
\]
The expected number of missing Nordbach generators is \(0.32\), while Sudrain has no shortage, so expected rental cost is
\[
0.32(45000)=14400\text{ EUR}.
\]
Total expected cost is therefore \(474400\) EUR.

8. **Answer**
   The cooperative should buy **6 generators for Nordbach** and **10 generators for Sudrain**. This meets the regulator’s 90% simultaneous-coverage condition at minimum expected total cost.

```json
{
  "objective_value": 474400,
  "objective_label": "minimum expected total cost in EUR",
  "decision": { "Nordbach_generators": 6, "Sudrain_generators": 10 },
  "sense": "min",
  "model_class": "two-district stochastic integer purchasing with a joint scenario-coverage chance constraint",
  "assumptions": [
    "The six scenario probabilities define the joint distribution of both districts' requirements.",
    "The regulator's 90% condition applies to the simultaneous event that both districts can be served from owned generators in the same scenario.",
    "Emergency generators can be rented after the season's requirements are known, at 45000 EUR per missing generator for the season.",
    "Generators are indivisible integer units and unused purchased generators have no salvage value.",
    "A coverage probability of exactly 0.90 satisfies the licence condition."
  ]
}
```