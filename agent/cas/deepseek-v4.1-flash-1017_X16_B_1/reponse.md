1. **Timeline**
   - At the **start of the month**, before customer orders are known, choose how many machine hours \(R\) to reserve on the CNC centre. Known then: processing times, product margins, reservation cost, overtime cost/cap, and the 24 possible order scenarios with equal probabilities.
   - During the first days of the month, the actual customer orders \((p,q)\) for brackets and housings become known.
   - After orders are known, choose production quantities for brackets and housings and whether to buy overtime. Unmet orders are declined. Known then: \(R\), actual orders, processing times, margins, overtime cost and cap.

2. **Unknowns**
   - The uncertain quantities are next month’s bracket orders \(P\) and housing orders \(Q\).
   - The data give 24 equally likely historical months. I treat these as the empirical joint distribution of \((P,Q)\), each with probability \(1/24\).

3. **Decision variables**
   - \(R\): machine hours reserved at the start of the month, units = machine-hours, domain \(R\ge 0\), chosen before demand is known.
   - For each scenario \(s\), \(x_s\): brackets produced, units = brackets, domain \(0\le x_s\le p_s\), chosen after demand is known.
   - For each scenario \(s\), \(y_s\): housings produced, units = housings, domain \(0\le y_s\le q_s\), chosen after demand is known.
   - For each scenario \(s\), \(o_s\): overtime machine-hours bought, units = machine-hours, domain \(0\le o_s\le 100\), chosen after demand is known.

4. **Requirements**
   - Reservation cost: firm cost, because the text says the reserved hours are “paid whether the hours are used or not.”
   - Capacity: firm constraint, “within the reserved hours” plus any overtime used.
   - Overtime limit: firm, “up to 100 overtime hours.”
   - Demand limits: firm upper bounds only; orders not made are “simply declined,” so there is no requirement to satisfy all orders.
   - Processing times: firm: bracket \(0.5\) h, housing \(0.8\) h.
   - Production can be split freely: quantities are continuous.
   - Overtime and production choices are trade-offs against profit, not mandatory.

5. **Objective**
   Maximise expected monthly profit:
   \[
   \max \; \mathbb E\!\left[30x_s+45y_s-70o_s\right]-40R,
   \]
   where margins are before machine-hour costs.

6. **Model**
   Let scenarios \(s=1,\dots,24\), each with probability \(1/24\), and let \((p_s,q_s)\) be the observed orders in scenario \(s\).
   \[
   \begin{aligned}
   \max \quad & \frac1{24}\sum_{s=1}^{24}\left(30x_s+45y_s-70o_s\right)-40R\\
   \text{s.t.}\quad
   & x_s\le p_s && \forall s\\
   & y_s\le q_s && \forall s\\
   & 0.5x_s+0.8y_s\le R+o_s && \forall s\\
   & 0\le o_s\le 100 && \forall s\\
   & R\ge 0,\quad x_s\ge 0,\quad y_s\ge 0 && \forall s.
   \end{aligned}
   \]

   Since overtime has cost \(70\) EUR/h while the best margin per machine-hour is \(30/0.5=60\) EUR/h for brackets, overtime is never profitable. Thus \(o_s=0\) in the optimum.

   At the optimum \(R=598\). This is the 18th-largest value of total required hours
   \[
   0.5p_s+0.8q_s.
   \]
   Just below \(598\), the expected gross marginal value of one more regular hour is
   \[
   \frac{18}{24}\cdot \frac{45}{0.8}=42.1875>40,
   \]
   while just above \(598\) it is
   \[
   \frac{17}{24}\cdot \frac{45}{0.8}=39.84375<40.
   \]
   Hence \(R=598\) is optimal.

   The resulting expected profit is
   \[
   9865.15625\text{ EUR per month}.
   \]

7. **Code**
```python
import numpy as np
from scipy.optimize import linprog

orders = [
    (612, 380), (540, 455), (700, 310), (455, 520),
    (580, 410), (630, 470), (390, 300), (720, 560),
    (505, 395), (660, 340), (470, 610), (598, 445),
    (530, 365), (690, 505), (420, 430), (610, 590),
    (575, 320), (480, 470), (745, 415), (555, 535),
    (640, 385), (500, 350), (685, 480), (600, 400)
]
n = len(orders)
dim = 1 + 3*n

def ip(s): return 1 + 3*s
def iq(s): return 1 + 3*s + 1
def io(s): return 1 + 3*s + 2

# Minimize negative profit:
# profit = -40R + (1/n) sum(30x + 45y - 70o)
c = np.zeros(dim)
c[0] = 40.0
for s, (p, q) in enumerate(orders):
    c[ip(s)] = -30.0 / n
    c[iq(s)] = -45.0 / n
    c[io(s)] =  70.0 / n

A = []
b = []

for s, (p, q) in enumerate(orders):
    # x_s <= p_s
    row = np.zeros(dim)
    row[ip(s)] = 1.0
    A.append(row); b.append(p)

    # y_s <= q_s
    row = np.zeros(dim)
    row[iq(s)] = 1.0
    A.append(row); b.append(q)

    # 0.5 x_s + 0.8 y_s <= R + o_s
    # 0.5 x_s + 0.8 y_s - R - o_s <= 0
    row = np.zeros(dim)
    row[0] = -1.0
    row[ip(s)] = 0.5
    row[iq(s)] = 0.8
    row[io(s)] = -1.0
    A.append(row); b.append(0.0)

bounds = [(0, None)]  # R
for _ in range(n):
    bounds += [(0, None), (0, None), (0, 100)]

res = linprog(
    c,
    A_ub=np.array(A),
    b_ub=np.array(b),
    bounds=bounds,
    method="highs"
)

print("success:", res.success)
print("reserved_machine_hours =", res.x[0])
print("expected_monthly_profit_EUR =", -res.fun)
```

This prints:
```text
success: True
reserved_machine_hours = 598.0
expected_monthly_profit_EUR = 9865.15625
```

8. **Answer**
   The workshop should reserve **598 machine hours** at the start of next month. It should not use overtime, and after demand is known it should first make all possible brackets, then use remaining regular capacity for housings up to demand. The maximum expected monthly profit is approximately **9,865.16 EUR**.

```json
{
  "objective_value": 9865.15625,
  "objective_label": "maximum expected monthly profit in EUR",
  "decision": { "reserved_machine_hours": 598 },
  "sense": "max",
  "model_class": "two-stage stochastic linear program with continuous recourse",
  "assumptions": [
    "The 24 historical months are an equally likely empirical distribution of next month's orders.",
    "Production quantities can be treated as continuous.",
    "Reserved machine hours can be chosen continuously and are paid whether used or not.",
    "Overtime is optional after demand is known up to 100 hours per month; at the optimum it is never profitable.",
    "Unmet orders are simply declined and incur no penalty."
  ]
}
```