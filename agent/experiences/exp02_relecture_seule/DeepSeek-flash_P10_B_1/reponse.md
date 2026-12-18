1. **Timeline**
   - At the start of the year, before the frost outcome is known, the utility chooses how many kilometres to inspect in each network area: city centre, industrial zone, residential outskirts. At this time it knows the network lengths, inspection unit costs, repair/emergency costs, historical frost cases and their probabilities, and its mean-risk objective.
   - The frost outcome is then realised: one of mild, normal, cold, severe, with the given failure counts by area.
   - Inspections identify a fraction of the kilometres that will fail. I model this fraction as proportional to the inspected share of each area, i.e. \(x_z/L_z\).
   - Inspected failing kilometres are repaired as planned at 11,000 EUR each. Remaining failing kilometres become emergencies with the area-specific emergency costs.

2. **Unknowns**
   - The frost case is uncertain: mild, normal, cold, severe, with probabilities \(0.45,0.30,0.20,0.05\).
   - Conditional on the frost case, failure counts by area are known from the data.
   - The exact locations of failing kilometres are not supplied. I use the standard proportional-inspection assumption: a fraction \(x_z/L_z\) of failures in area \(z\) is found before failure.

3. **Decision variables**
   - \(x_C\): kilometres inspected in the city centre, continuous, \(0\le x_C\le 70\), chosen before frost.
   - \(x_I\): kilometres inspected in the industrial zone, continuous, \(0\le x_I\le 50\), chosen before frost.
   - \(x_O\): kilometres inspected in the residential outskirts, continuous, \(0\le x_O\le 120\), chosen before frost.
   - Auxiliary variables \(q_s\ge0\) in the linear programming formulation are not real decisions; they represent positive deviations above the mean for each frost case.

4. **Requirements**
   - Inspection budget:  
     \(3100x_C+1900x_I+1400x_O\le 420000\).  
     The text says “The annual budget is 420,000 EUR,” which I treat as a firm upper bound.
   - Physical length limits: \(0\le x_C\le70,\;0\le x_I\le50,\;0\le x_O\le120\), firm physical restrictions.
   - Inspected failing mains cost 11,000 EUR each in planned repairs; uninspected failures cost the given emergency amounts. These are firm cost rules.
   - The mean-risk trade-off is not a hard constraint. The board “wants the average kept low” but is “willing to accept a somewhat higher average to get a steadier one,” and it “weighs one euro of average overrun above the mean as heavily as three euros of mean cost.”

5. **Objective**
   Minimise the expected yearly bill plus three times the expected positive deviation above its mean:
   \[
   \min \;\mathbb E[C]+3\,\mathbb E[(C-\mathbb E[C])^+].
   \]
   Equivalently, using \(q_s\ge C_s-\mu\) and \(q_s\ge0\),
   \[
   \min \;\mu+3\sum_s p_s q_s.
   \]

6. **Model**
   Let \(z\in\{C,I,O\}\), with
   \[
   L=(70,50,120),\quad c=(3100,1900,1400),\quad e=(64000,38000,21000),
   \]
   planned repair cost \(r=11000\), scenarios \(s\in\{m,n,c,s\}\), probabilities
   \[
   p=(0.45,0.30,0.20,0.05),
   \]
   and failure counts
   \[
   F=
   \begin{pmatrix}
   3&2&6\\
   5&4&9\\
   9&6&14\\
   16&11&23
   \end{pmatrix}.
   \]
   For scenario \(s\), the yearly cost is
   \[
   C_s
   =
   \sum_z c_z x_z
   +
   \sum_z F_{s,z}\left[r\frac{x_z}{L_z}+e_z\left(1-\frac{x_z}{L_z}\right)\right].
   \]
   Then
   \[
   \mu=\sum_s p_s C_s,
   \qquad
   q_s\ge C_s-\mu,\quad q_s\ge0.
   \]
   The optimisation is
   \[
   \begin{aligned}
   \min\quad & \mu+3\sum_s p_s q_s\\
   \text{s.t.}\quad
   &3100x_C+1900x_I+1400x_O\le420000,\\
   &0\le x_C\le70,\quad 0\le x_I\le50,\quad 0\le x_O\le120,\\
   &q_s\ge C_s-\mu,\quad q_s\ge0\quad\forall s.
   \end{aligned}
   \]

   Solving gives:
   \[
   x_C=70,\qquad x_I=50,\qquad x_O=0.
   \]
   The scenario costs are:
   \[
   C_m=493000,\quad C_n=600000,\quad C_c=771000,\quad C_s=1092000.
   \]
   Hence
   \[
   \mu=610650,
   \]
   the only positive deviations above the mean are cold and severe:
   \[
   C_c-\mu=160350,\qquad C_s-\mu=481350.
   \]
   Therefore
   \[
   \mathbb E[(C-\mu)^+]
   =0.20(160350)+0.05(481350)
   =56137.5,
   \]
   and the objective value is
   \[
   610650+3(56137.5)=779062.5.
   \]

7. **Code**
```python
import numpy as np
from scipy.optimize import linprog

L = np.array([70., 50., 120.])
c = np.array([3100., 1900., 1400.])
e = np.array([64000., 38000., 21000.])
r = 11000.
p = np.array([0.45, 0.30, 0.20, 0.05])
F = np.array([[3., 2., 6.],
              [5., 4., 9.],
              [9., 6., 14.],
              [16., 11., 23.]])

A = F @ e
b = c[None, :] - ((e - r)[None, :] / L[None, :]) * F

mean_A = p @ A
mean_b = p @ b
r0 = A - mean_A
rcoef = b - mean_b[None, :]

# variables: [x_C, x_I, x_O, q_mild, q_normal, q_cold, q_severe]
obj = np.concatenate([mean_b, 3.0 * p])

budget_row = np.concatenate([c, np.zeros(4)])
risk_rows = np.hstack([rcoef, -np.eye(4)])
A_ub = np.vstack([budget_row, risk_rows])
b_ub = np.concatenate([[420000.], -r0])

bounds = [(0, L[0]), (0, L[1]), (0, L[2])] + [(0, None)] * 4

res = linprog(obj, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
objective = mean_A + res.fun

print(res.success, res.message)
print("x_C, x_I, x_O =", res.x[:3])
print("q =", res.x[3:])
print("mean cost =", mean_A + mean_b @ res.x[:3])
print("objective =", objective)
```

8. **Answer**
   The utility should inspect **all 70 km of the city centre** and **all 50 km of the industrial zone**, and inspect **0 km of the residential outskirts**. This uses  
   \[
   70(3100)+50(1900)=217000+95000=312000
   \]
   EUR of the 420,000 EUR inspection budget, leaving 108,000 EUR unspent. Spending the remaining budget on outskirts inspections would worsen the stated mean-risk objective. The expected yearly bill is 610,650 EUR, the expected positive deviation above the mean is 56,137.5 EUR, and the optimised objective value is 779,062.5 EUR.

```json
{
  "objective_value": 779062.5,
  "decision": {
    "city_centre_km": 70.0,
    "industrial_zone_km": 50.0,
    "residential_outskirts_km": 0.0,
    "city_centre_budget_eur": 217000.0,
    "industrial_zone_budget_eur": 95000.0,
    "residential_outskirts_budget_eur": 0.0,
    "total_inspection_budget_eur": 312000.0
  },
  "sense": "min",
  "model_class": "Stochastic linear program with expected positive-semideviation mean-risk objective",
  "assumptions": [
    "The inspection budget is an upper limit; unspent inspection funds are allowed.",
    "The inspection decision is made before the frost outcome is known.",
    "Failure locations are uniformly distributed within each network area, so the expected fraction of failures detected by inspection is x_z/L_z.",
    "The risk penalty is three times the expected positive deviation of the yearly bill above its mean.",
    "Inspected failing kilometres incur the planned repair cost of 11,000 EUR instead of the emergency failure cost."
  ]
}
```