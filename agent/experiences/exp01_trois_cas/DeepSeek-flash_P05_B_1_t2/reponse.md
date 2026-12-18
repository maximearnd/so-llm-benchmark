1. **Timeline**

   - **Before the season:** The cooperative chooses contracted tanker capacity for the northern, hill, valley and trunk runs. At that moment it knows the route structure, the cost coefficients, the farm output shares, the three possible weekly-output scenarios and their probabilities, and the plant’s 70,000 L/week absorption limit. It does not know the actual weekly output.
   - **Each Monday morning:** The actual total weekly output becomes known. The cooperative then decides how much Fontbelle milk to send on the hill run and how much on the valley run.
   - **After collection:** Milk is transported to the plant. Capacity cannot be changed, there is no farm storage, and there is no alternative buyer.

2. **Unknowns**

   The weekly total output is uncertain:
   \[
   T\in\{48,\ 62,\ 75\}\quad\text{thousand litres/week}
   \]
   with
   \[
   P(48)=0.25,\quad P(62)=0.5,\quad P(75)=0.25.
   \]
   Farm shares are fixed fractions of \(T\):
   - Bruyeres: \(0.20T\)
   - Combelle: \(0.15T\)
   - Darnac: \(0.20T\)
   - Eyzac: \(0.15T\)
   - Fontbelle: \(0.15T\)
   - Gazeau: \(0.15T\)

   Thus the northern run handles \(0.55T\), and the trunk run handles the southern total \(0.45T\).

3. **Decision variables**

   Capacity variables, chosen before the season, in thousand litres/week:
   \[
   x_N,x_H,x_V,x_T\ge 0.
   \]
   Here \(x_N\) is northern-run capacity, \(x_H\) hill-run capacity, \(x_V\) valley-run capacity, and \(x_T\) trunk-run capacity.

   For each scenario \(s\in\{\text{dry},\text{ordinary},\text{wet}\}\), after \(T_s\) is known:
   \[
   f^H_s\ge 0,\qquad f^V_s\ge 0
   \]
   are the thousand litres/week of Fontbelle sent by the hill run and valley run respectively, with
   \[
   f^H_s+f^V_s=0.15T_s.
   \]

4. **Requirements**

   - Capacity is fixed before the season and cannot be exceeded. This is firm.
   - All produced milk must reach the plant: the text says “Milk that is produced must reach the plant: there is no storage at the farms and no alternative buyer in the region.” This is firm.
   - The plant can absorb at most 70,000 litres/week: “The plant can absorb at most 70,000 litres per week.” This is firm.
   - Fontbelle can be allocated between the hill and valley runs. This is a routing flexibility.
   - The objective is to minimize expected cost, not to maximize production or revenue.

5. **Objective**

   Minimize expected total weekly cost:
   \[
   180x_N+220x_H+260x_V+340x_T
   +\mathbb E[\text{transport cost}],
   \]
   measured in EUR per week, with capacities in thousand litres/week.

6. **Model**

   For scenario \(s\), define
   \[
   n_s=0.55T_s,\quad e_s=0.15T_s,\quad F_s=0.15T_s,\quad
   g_s=0.15T_s,\quad z_s=0.45T_s.
   \]
   The stochastic program is
   \[
   \begin{aligned}
   \min\quad
   &180x_N+220x_H+260x_V+340x_T\\
   &+\sum_s p_s\left[12n_s+18(e_s+f^H_s)+22(g_s+f^V_s)+28z_s\right]\\
   \text{s.t.}\quad
   &n_s\le x_N && \forall s\\
   &e_s+f^H_s\le x_H && \forall s\\
   &g_s+f^V_s\le x_V && \forall s\\
   &z_s\le x_T && \forall s\\
   &f^H_s+f^V_s=F_s && \forall s\\
   &n_s+z_s\le 70 && \forall s\\
   &x_N,x_H,x_V,x_T\ge 0\\
   &f^H_s,f^V_s\ge 0 && \forall s.
   \end{aligned}
   \]
   But
   \[
   n_s+z_s=0.55T_s+0.45T_s=T_s.
   \]
   Therefore the plant-capacity constraint requires \(T_s\le 70\) for every scenario. In the wet scenario,
   \[
   T_{\text{wet}}=75>70.
   \]
   Since the wet scenario has positive probability \(0.25\), and all milk must reach the plant, there is no feasible capacity plan. No routing choice or capacity level can fix this, because the total amount produced already exceeds the plant limit.

7. **Code**

```python
import numpy as np
from scipy.optimize import linprog

T = np.array([48.0, 62.0, 75.0])   # thousand L/week
p = np.array([0.25, 0.50, 0.25])

# Fixed group quantities by scenario
N = 0.55 * T   # northern run
E = 0.15 * T   # Eyzac on hill
F = 0.15 * T   # Fontbelle
G = 0.15 * T   # Gazeau on valley
Z = 0.45 * T   # all southern milk on trunk

# Variables:
# xN, xH, xV, xT,
# fH_dry, fV_dry, fH_ord, fV_ord, fH_wet, fV_wet
nvar = 4 + 2 * 3
c = np.zeros(nvar)
c[:4] = [180.0, 220.0, 260.0, 340.0]

const = 0.0
for s in range(3):
    c[4 + 2*s] = p[s] * 18.0
    c[5 + 2*s] = p[s] * 22.0
    const += p[s] * (12.0*N[s] + 18.0*E[s] + 22.0*G[s] + 28.0*Z[s])

A_ub = []
b_ub = []
A_eq = []
b_eq = []

for s in range(3):
    # N_s <= xN
    row = np.zeros(nvar); row[0] = -1.0
    A_ub.append(row); b_ub.append(-N[s])

    # E_s + fH_s <= xH
    row = np.zeros(nvar); row[1] = -1.0; row[4 + 2*s] = 1.0
    A_ub.append(row); b_ub.append(-E[s])

    # G_s + fV_s <= xV
    row = np.zeros(nvar); row[2] = -1.0; row[5 + 2*s] = 1.0
    A_ub.append(row); b_ub.append(-G[s])

    # Z_s <= xT
    row = np.zeros(nvar); row[3] = -1.0
    A_ub.append(row); b_ub.append(-Z[s])

    # Plant absorption: N_s + Z_s = T_s <= 70
    # This is a constant row. If 70 - T_s < 0, the LP is infeasible.
    row = np.zeros(nvar)
    A_ub.append(row); b_ub.append(70.0 - (N[s] + Z[s]))

    # Fontbelle split: fH_s + fV_s = F_s
    row = np.zeros(nvar); row[4 + 2*s] = 1.0; row[5 + 2*s] = 1.0
    A_eq.append(row); b_eq.append(F[s])

bounds = [(0.0, None)] * nvar

res = linprog(
    c,
    A_ub=np.array(A_ub), b_ub=np.array(b_ub),
    A_eq=np.array(A_eq), b_eq=np.array(b_eq),
    bounds=bounds,
    method="highs"
)

if not res.success:
    print("Status: infeasible")
    print("No capacity plan satisfies all requirements in every scenario.")
    print("Wet-week total output =", T[2], "thousand L/week; plant limit = 70.")
else:
    xN, xH, xV, xT = res.x[:4]
    f = res.x[4:].reshape(3, 2)
    print("xN, xH, xV, xT =", xN, xH, xV, xT)
    print("Fontbelle via hill/valley by scenario =", f)
    print("Expected total cost EUR/week =", res.fun + const)
```

The relevant output is that the LP is infeasible. In particular, the wet scenario produces 75,000 L/week while the plant can absorb at most 70,000 L/week, so there is no feasible capacity contract under the stated firm requirements.

8. **Answer**

   Under the literal requirements, the problem has **no feasible solution**. The cooperative cannot contract any capacities that guarantee all produced milk reaches the plant in the wet scenario while respecting the plant’s maximum absorption of 70,000 L/week. Therefore no capacity recommendation can be made unless the model is changed, for example by allowing disposal of the excess or by increasing the plant’s capacity.

```json
{
  "objective_value": null,
  "objective_label": "undefined: problem is infeasible; no feasible expected cost per week",
  "decision": {},
  "sense": "min",
  "model_class": "infeasible two-stage stochastic linear program due to wet-week plant-capacity violation",
  "assumptions": [
    "The plant absorption limit of 70,000 litres/week is a hard constraint.",
    "All milk produced must reach the plant; no farm storage, disposal, or alternative buyer is allowed.",
    "The wet scenario has positive probability 0.25, so any feasible capacity plan must be feasible in that scenario.",
    "No relaxation is made to permit discarding milk at the plant or elsewhere; if such disposal were allowed, the problem would have a different feasible solution."
  ]
}
```