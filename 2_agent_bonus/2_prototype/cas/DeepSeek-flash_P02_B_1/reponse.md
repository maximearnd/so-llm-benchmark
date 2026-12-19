### 1. Timeline

1. **March:** The manager chooses the number of volunteer teams \(T\) to commit to.  
   Known at this point: team size, volunteer cost, team capacity, attendance distribution, agency cost, and unnecessary-team donation cost.  
   Unknown: actual attendance, weather, and transport strike outcome.

2. **Final week before the event:** Attendance forecasts become reliable. The manager learns the attendance scenario \(N\), hence the required number of full teams \(R=N/600\).  
   If \(T<R\), she hires agency workers to cover the shortfall.  
   Known at this point: \(T\), actual/reliable attendance \(N\), and therefore required staff.

3. **Event/cost realization:** Costs are paid. If \(T>R\), the extra \(T-R\) teams are unnecessary and incur the additional 90 EUR donation each.

### 2. Unknowns

Attendance \(N\) is uncertain:

\[
N \in \{24000,30000,36000,42000\}
\]

with probabilities:

\[
P(N=24000)=0.15,\quad
P(N=30000)=0.35,\quad
P(N=36000)=0.35,\quad
P(N=42000)=0.15.
\]

Since one full team covers 600 visitors, the required number of teams is:

\[
R = N/600 \in \{40,50,60,70\}.
\]

### 3. Decision variables

- \(T\): number of volunteer teams committed in March.  
  Units: teams. Domain: \(T \in \mathbb{Z}_{\ge 0}\). Chosen in March before attendance is known.

- \(A_i\): number of agency workers hired in scenario \(i\).  
  Units: workers. Domain: \(A_i \in \mathbb{Z}_{\ge 0}\). Chosen in the final week after attendance scenario \(i\) is known.

- \(U_i\): number of unnecessary committed teams in scenario \(i\).  
  Units: teams. Domain: \(U_i \in \mathbb{Z}_{\ge 0}\). Determined after attendance is known.

### 4. Requirements

- A team is eight people: firm requirement. Quote: “A team is eight people.”
- Teams are committed in March: firm requirement. Quote: “The festival manager has to tell the associations in March how many teams she commits to.”
- All visitors must be covered: firm requirement. Quote: “If the committed teams are not enough, the festival hires staff from an events agency...”
- Agency staff have a minimum of six hours: firm cost condition. Quote: “minimum of six hours.”
- Agency staff can be booked in any number: firm flexibility. Quote: “Agency staff can be booked in any number.”
- Unnecessary teams cost an extra 90 EUR each: cost to be traded off, not a requirement. Quote: “an unnecessary team costs the festival a further 90 EUR.”

### 5. Objective

Minimize the expected total staffing cost:

\[
\text{volunteer cost} + \text{expected agency cost} + \text{expected unnecessary-team donation cost}.
\]

### 6. Model

Let scenarios be indexed by \(i=1,\dots,4\), with attendance \(N_i\), probability \(p_i\), and required teams:

\[
R_i = \frac{N_i}{600}.
\]

The optimization model is:

\[
\min \quad 1120T + \sum_i p_i \left(228A_i + 90U_i\right)
\]

subject to:

\[
8T + A_i \ge \frac{N_i}{75} = 8R_i \quad \forall i
\]

\[
U_i \ge T - R_i \quad \forall i
\]

\[
T, A_i, U_i \in \mathbb{Z}_{\ge 0}.
\]

The volunteer cost per team is:

\[
8 \times 140 = 1120.
\]

The agency cost per worker is:

\[
38 \times 6 = 228.
\]

Since costs are positive, the optimal recourse is:

\[
A_i = \max(0, 8(R_i - T)),
\]

\[
U_i = \max(0, T - R_i).
\]

Thus the expected cost for a chosen \(T\) is:

\[
1120T + \sum_i p_i\left(228\max(0,8(R_i-T)) + 90\max(0,T-R_i)\right).
\]

### 7. Code

```python
from fractions import Fraction

scenarios = [
    (24000, Fraction(15, 100)),
    (30000, Fraction(35, 100)),
    (36000, Fraction(35, 100)),
    (42000, Fraction(15, 100)),
]

def expected_cost(T):
    total = Fraction(1120 * T, 1)
    for N, p in scenarios:
        R = N // 600
        if T < R:
            A = 8 * (R - T)
            total += p * (228 * A)
        elif T > R:
            U = T - R
            total += p * (90 * U)
    return total

best_T = min(range(0, 71), key=expected_cost)
best_cost = expected_cost(best_T)

print("teams_committed =", best_T)
print("expected_cost =", float(best_cost))
```

This gives:

```text
teams_committed = 50
expected_cost = 67991.0
```

### 8. Answer

The festival manager should commit to **50 volunteer teams** in March. This gives an expected staffing cost of **67,991 EUR**.

```json
{
  "objective_value": 67991.0,
  "decision": { "teams_committed": 50 },
  "sense": "min",
  "model_class": "stochastic integer program with recourse (newsvendor-style)",
  "assumptions": [
    "Agency workers cost 38 EUR/hour for the minimum 6 hours, i.e. 228 EUR per worker",
    "Attendance scenarios are exact and all attendance figures are multiples of 600, so no ceiling/rounding is needed",
    "The 90 EUR donation applies per unnecessary whole team",
    "Agency workers can be hired individually and are used only to cover any shortfall"
  ]
}
```