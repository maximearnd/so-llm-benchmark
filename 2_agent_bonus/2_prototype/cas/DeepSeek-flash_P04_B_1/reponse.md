1. **Timeline**
   - **February (decision):** The manager chooses how many hectares to allocate to dairy, beef, and sheep. At this moment the manager knows the total grassland area (300 ha), the ordinary-year yields, the three possible yield multipliers and their probabilities, all costs and prices, and the cooperative contract terms. The manager does **not** know whether the coming year will be good, ordinary, or poor.
   - **During the year (no decision):** The yield state is realized. Grass growth and animal production are determined by the chosen hectares and the realized multiplier. Once animals are bought and paddocks allocated, nothing can be changed.
   - **End of year (no decision):** Production is sold, contract shortfalls/excesses are settled mechanically at the stated prices, and costs are paid.

2. **Unknowns**
   - The yield state \(S\in\{G,O,P\}\), with multipliers \(s_G=1.15\), \(s_O=1.00\), \(s_P=0.80\), each with probability \(1/3\).
   - Actual per-hectare yields are uncertain because they scale with \(S\):
     - dairy milk: \(9.5s\) t/ha,
     - beef carcass: \(0.55s\) t/ha,
     - lamb carcass: \(0.38s\) t/ha.
   - Total production and contract shortfalls/excesses are therefore uncertain until the state is known.

3. **Decision variables**
   - \(x_D\): hectares allocated to dairy. Units: ha. Domain: \(x_D\ge 0\). Chosen in February before the yield state is known.
   - \(x_B\): hectares allocated to beef. Units: ha. Domain: \(x_B\ge 0\). Chosen in February before the yield state is known.
   - \(x_S\): hectares allocated to sheep. Units: ha. Domain: \(x_S\ge 0\). Chosen in February before the yield state is known.
   - Auxiliary variables for production, shortfall, and excess are not decisions; they are determined by the state and the hectare allocation.

4. **Requirements**
   - **Land allocation:** \(x_D+x_B+x_S=300\). The text says “farms 300 hectares” and “decides how to split that grassland between three enterprises,” so this is a firm requirement.
   - **Nonnegativity:** \(x_D,x_B,x_S\ge 0\). Firm.
   - **Cooperative contracts:** The farm “has committed” to deliver 1,500 t milk and 32 t lamb. If it produces less, it “buys the difference from neighbouring farms to honour the contract” at the stated buy-in prices. Thus the contract is firm in the sense that delivery must occur, but production shortfalls are allowed at a cost. This is modeled as a soft requirement via the piecewise revenue function, not as a hard constraint \(Q\ge\) commitment.
   - **Beef:** “Beef sits outside the cooperative contract and sells on the open market at 4,900 EUR per tonne, in any quantity.” No quantity constraint.

5. **Objective**
   Maximize the expected profit over the three equally likely yield states. Profit equals milk revenue plus lamb revenue plus beef revenue minus feed, veterinary, and labour costs.

6. **Model**

Let \(s_G=1.15\), \(s_O=1.00\), \(s_P=0.80\), each with probability \(1/3\). For a state with multiplier \(s\):

\[
M_s = 9.5s\,x_D,\qquad L_s=0.38s\,x_S,\qquad B_s=0.55s\,x_B.
\]

Milk revenue:
\[
R_M(M_s)=
\begin{cases}
480(1500)-620(1500-M_s), & M_s\le 1500,\\
480(1500)+290(M_s-1500), & M_s\ge 1500.
\end{cases}
\]

Lamb revenue:
\[
R_L(L_s)=
\begin{cases}
7400(32)-9100(32-L_s), & L_s\le 32,\\
7400(32)+5900(L_s-32), & L_s\ge 32.
\end{cases}
\]

Beef revenue:
\[
R_B(B_s)=4900B_s.
\]

Cost:
\[
C=3100x_D+1450x_B+1150x_S.
\]

The optimization is:
\[
\max_{x_D,x_B,x_S\ge 0}\quad
\frac{1}{3}\sum_{s\in\{s_G,s_O,s_P\}}
\left[
R_M(9.5s\,x_D)+R_L(0.38s\,x_S)+4900(0.55s\,x_B)-C
\right]
\]
subject to
\[
x_D+x_B+x_S=300.
\]

7. **Code**

```python
import numpy as np
from scipy.optimize import linprog

states = [1.15, 1.00, 0.80]
n = len(states)

# Variables: xD, xB, xS, then for each state: shM, exM, shL, exL
xD, xB, xS = 0, 1, 2

def idx_shM(i): return 3 + 4*i
def idx_exM(i): return 3 + 4*i + 1
def idx_shL(i): return 3 + 4*i + 2
def idx_exL(i): return 3 + 4*i + 3

N = 3 + 4*n
c = np.zeros(N)

for i, s in enumerate(states):
    w = 1.0/3.0
    # Negative because linprog minimizes
    c[xD] += -w * (480*9.5*s - 3100)
    c[xB] += -w * (2695*s - 1450)
    c[xS] += -w * (7400*0.38*s - 1150)
    c[idx_shM(i)] += -w * (-140)
    c[idx_exM(i)] += -w * (-190)
    c[idx_shL(i)] += -w * (-1700)
    c[idx_exL(i)] += -w * (-1500)

A_eq = np.zeros((1, N))
A_eq[0, xD] = 1
A_eq[0, xB] = 1
A_eq[0, xS] = 1
b_eq = [300]

A_ub = []
b_ub = []

for i, s in enumerate(states):
    # shM + M >= 1500  ->  -M - shM <= -1500
    row = np.zeros(N)
    row[xD] = -9.5*s
    row[idx_shM(i)] = -1
    A_ub.append(row)
    b_ub.append(-1500)

    # exM >= M - 1500  ->  M - exM <= 1500
    row = np.zeros(N)
    row[xD] = 9.5*s
    row[idx_exM(i)] = -1
    A_ub.append(row)
    b_ub.append(1500)

    # shL + L >= 32  ->  -L - shL <= -32
    row = np.zeros(N)
    row[xS] = -0.38*s
    row[idx_shL(i)] = -1
    A_ub.append(row)
    b_ub.append(-32)

    # exL >= L - 32  ->  L - exL <= 32
    row = np.zeros(N)
    row[xS] = 0.38*s
    row[idx_exL(i)] = -1
    A_ub.append(row)
    b_ub.append(32)

res = linprog(
    c,
    A_ub=np.array(A_ub),
    b_ub=np.array(b_ub),
    A_eq=A_eq,
    b_eq=b_eq,
    bounds=[(0, None)] * N,
    method="highs"
)

print("success:", res.success)
print("message:", res.message)
print("dairy ha =", res.x[xD])
print("beef ha  =", res.x[xB])
print("sheep ha =", res.x[xS])
print("expected profit =", -res.fun)
```

8. **Answer**

The optimal allocation is approximately:

- Dairy: \(157.895\) ha
- Beef: \(36.842\) ha
- Sheep: \(105.263\) ha

This gives an expected profit of approximately **€393,503.95**.

```json
{
  "objective_value": 393503.947368,
  "decision": {
    "dairy_hectares": 157.894736842,
    "beef_hectares": 36.842105263,
    "sheep_hectares": 105.263157895
  },
  "sense": "max",
  "model_class": "stochastic linear programming with piecewise-linear contract revenue",
  "assumptions": [
    "All 300 hectares are allocated among the three enterprises.",
    "Costs are per hectare and do not vary with the yield state.",
    "Shortfall purchases are delivered under the cooperative contract and receive the cooperative price, so the net shortfall cost is the difference between the purchase price and the cooperative price.",
    "The three yield states are equally likely and independent of the allocation decision."
  ]
}
```