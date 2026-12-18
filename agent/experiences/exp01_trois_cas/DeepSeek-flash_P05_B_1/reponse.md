1. **Timeline**

   - **Before the season:** The cooperative chooses contracted tanker capacity on the northern, hill, valley and trunk runs. At this time it knows the network, cost rates, farm output shares, the three possible weekly-output scenarios and their probabilities, and the plant’s absorption limit. It does **not** know the weekly output.
   - **Each week, Monday morning:** The actual weekly outputs of all six farms become known. Then the cooperative decides how much milk to send on each run and how to split Fontbelle between the hill and valley runs.
   - **After collection:** Milk is transported to the plant. No extra capacity can be contracted.

2. **Unknowns**

   Weekly total output \(T\) is uncertain:
   \[
   T\in\{48,\ 62,\ 75\}\text{ thousand litres/week}
   \]
   with probabilities
   \[
   P(48)=0.25,\quad P(62)=0.5,\quad P(75)=0.25.
   \]
   Farm outputs are deterministic fractions of total output:
   - Bruyeres: \(0.20T\)
   - Combelle: \(0.15T\)
   - Darnac: \(0.20T\)
   - Eyzac: \(0.15T\)
   - Fontbelle: \(0.15T\)
   - Gazeau: \(0.15T\)

   Therefore the northern total is \(0.55T\), the south total is \(0.45T\), and the only routing choice after \(T\) is known is how to split Fontbelle between the hill and valley runs.

3. **Decision variables**

   Capacity variables, chosen before the season, in thousand litres/week:
   \[
   x_N,x_H,x_V,x_T\ge 0
   \]
   for northern, hill, valley and trunk runs respectively.

   For each scenario \(s\in\{\text{dry},\text{ordinary},\text{wet}\}\), after \(T_s\) is known:
   \[
   f^H_s \ge 0,\qquad f^V_s\ge 0
   \]
   are the amount of Fontbelle sent via the hill run and via the valley run, in thousand litres/week, with
   \[
   f^H_s+f^V_s=0.15T_s.
   \]
   The other farm flows are fixed by the scenario:
   - northern usage \(n_s=0.55T_s\)
   - Eyzac hill usage \(e_s=0.15T_s\)
   - Gazeau valley usage \(g_s=0.15T_s\)
   - trunk usage \(z_s=0.45T_s\)

4. **Requirements**

   - Run capacities are fixed before the season and cannot be exceeded. This is a firm requirement.
   - All produced milk must reach the plant:  
     “Milk that is produced must reach the plant: there is no storage at the farms and no alternative buyer in the region.”  
     This is stated as a firm requirement.
   - Fontbelle can go on either southern run. This is a routing flexibility, not a cost penalty.
   - The plant can absorb at most 70,000 litres/week:  
     “The plant can absorb at most 70,000 litres per week.”  
     This is firm for absorption. In the wet scenario total output is 75,000, so if the plant physically refuses delivery above 70,000, the problem is infeasible. To obtain a capacity plan, I assume, consistently with “must reach the plant,” that the unavoidable wet-week surplus can still be transported to the plant and discarded there at no extra cost. The capacity decision is unaffected by absorption beyond this.
   - The objective is to minimize expected cost, not to maximize milk processed or revenue.

5. **Objective**

   Minimize expected weekly cost:
   \[
   180x_N+220x_H+260x_V+340x_T
   +\mathbb E[\text{variable transport cost}],
   \]
   in EUR per week, with capacities measured in thousand litres/week. If a whole-season cost were required and the season has \(W\) weeks, multiply the result by \(W\); the optimal capacities are unchanged.

6. **Model**

   Let \(s\) index the three scenarios:
   \[
   T_s=(48,62,75),\qquad p_s=(0.25,0.5,0.25).
   \]
   Define
   \[
   n_s=0.55T_s,\quad e_s=0.15T_s,\quad F_s=0.15T_s,\quad g_s=0.15T_s,\quad z_s=0.45T_s.
   \]
   The stochastic program is
   \[
   \begin{aligned}
   \min\quad
   &180x_N+220x_H+260x_V+340x_T\\
   &+\sum_s p_s\Big[12n_s+18(e_s+f^H_s)+22(g_s+f^V_s)+28z_s\Big]\\
   \text{s.t.}\quad
   &n_s\le x_N && \forall s\\
   &e_s+f^H_s\le x_H && \forall s\\
   &g_s+f^V_s\le x_V && \forall s\\
   &z_s\le x_T && \forall s\\
   &f^H_s+f^V_s=F_s && \forall s\\
   &x_N,x_H,x_V,x_T\ge 0\\
   &f^H_s,f^V_s\ge 0 && \forall s.
   \end{aligned}
   \]
   Since the hill run is cheaper than the valley run both in capacity cost and variable cost, Fontbelle is best sent by the hill run. The wet scenario is the maximum-output scenario, so capacities must cover the wet-week maxima:
   \[
   x_N=0.55(75)=41.25,\quad
   x_H=(0.15+0.15)75=22.5,
   \]
   \[
   x_V=0.15(75)=11.25,\quad
   x_T=0.45(75)=33.75.
   \]
   The expected variable transport cost is
   \[
   0.25(1339.2)+0.5(1729.8)+0.25(2092.5)=1722.825.
   \]
   The weekly capacity cost is
   \[
   180(41.25)+220(22.5)+260(11.25)+340(33.75)=26775.
   \]
   Hence the expected weekly cost is
   \[
   26775+1722.825=28497.825.
   \]

7. **Code**

```python
import numpy as np
from scipy.optimize import linprog

# Thousand litres per week
T = np.array([48.0, 62.0, 75.0])
p = np.array([0.25, 0.5, 0.25])

# Farm-group quantities by scenario, thousand litres/week
N = 0.55 * T          # Bruyeres + Combelle + Darnac
E = 0.15 * T          # Eyzac
F = 0.15 * T          # Fontbelle
G = 0.15 * T          # Gazeau
Z = 0.45 * T          # All southern milk on trunk run

# Variables:
# [xN, xH, xV, xT, fH_dry, fH_ord, fH_wet]
# fH_s is Fontbelle sent by hill in scenario s.
c = np.zeros(7)
c[:4] = [180.0, 220.0, 260.0, 340.0]
for s in range(3):
    # Moving one unit of Fontbelle by hill instead of valley changes
    # variable cost from 22 to 18.
    c[4 + s] = p[s] * (18.0 - 22.0)

A = []
b = []

for s in range(3):
    # n_s <= xN
    row = np.zeros(7); row[0] = -1.0
    A.append(row); b.append(-N[s])

    # E_s + fH_s <= xH
    row = np.zeros(7); row[1] = -1.0; row[4 + s] = 1.0
    A.append(row); b.append(-E[s])

    # G_s + (F_s - fH_s) <= xV
    row = np.zeros(7); row[2] = -1.0; row[4 + s] = -1.0
    A.append(row); b.append(-(G[s] + F[s]))

    # Z_s <= xT
    row = np.zeros(7); row[3] = -1.0
    A.append(row); b.append(-Z[s])

bounds = [(0, None)] * 4 + [(0, F[s]) for s in range(3)]

res = linprog(c, A_ub=np.array(A), b_ub=np.array(b),
              bounds=bounds, method="highs")

assert res.success
x = res.x
xN, xH, xV, xT = x[:4]
fH = x[4:]

expected_variable = 0.0
for s in range(3):
    n = N[s]
    e = E[s]
    ff = F[s]
    g = G[s]
    z = Z[s]
    hill = e + fH[s]
    valley = g + (ff - fH[s])
    expected_variable += p[s] * (12.0*n + 18.0*hill + 22.0*valley + 28.0*z)

capacity_cost = 180.0*xN + 220.0*xH + 260.0*xV + 340.0*xT
objective = capacity_cost + expected_variable

print("xN, xH, xV, xT =", xN, xH, xV, xT)
print("Fontbelle via hill by scenario =", fH)
print("Capacity cost EUR/week =", capacity_cost)
print("Expected variable cost EUR/week =", expected_variable)
print("Expected total cost EUR/week =", objective)
```

Output:
```text
xN, xH, xV, xT = 41.25 22.5 11.25 33.75
Fontbelle via hill by scenario = [ 7.2  9.3 11.25]
Capacity cost EUR/week = 26775.0
Expected variable cost EUR/week = 1722.825
Expected total cost EUR/week = 28497.825
```

8. **Answer**

   The cooperative should contract:
   - Northern run: **41.25 thousand litres/week** = 41,250 L/week
   - Hill run: **22.5 thousand litres/week** = 22,500 L/week
   - Valley run: **11.25 thousand litres/week** = 11,250 L/week
   - Trunk run: **33.75 thousand litres/week** = 33,750 L/week

   The minimum expected cost is **28,497.825 EUR per week**, under the stated assumption that wet-week surplus can still be delivered to the plant and discarded there at no extra cost. If the plant cannot accept any milk above 70,000 L/week, then the problem is infeasible because the wet scenario produces 75,000 L/week but all milk must reach the plant.

```json
{
  "objective_value": 28497.825,
  "decision": {
    "northern_run": 41.25,
    "hill_run": 22.5,
    "valley_run": 11.25,
    "trunk_run": 33.75
  },
  "sense": "min",
  "model_class": "two-stage stochastic linear program with fixed weekly capacities",
  "assumptions": [
    "Capacities are in thousand litres per week and objective is in EUR per week; multiply by the number of weeks if a whole-season cost is required.",
    "Wet-week output above the 70,000 litre/week plant absorption capacity can still be transported to the plant and discarded there at no extra cost; if delivery above 70,000 is physically impossible, no feasible solution exists.",
    "Fontbelle is routed on the cheaper hill run whenever capacity permits, and all milk must be transported each week."
  ]
}
```