### 1. Timeline
- **Each evening, before next morning’s demand is known:** the laundry chooses how many clean packs \(q_A,q_B,q_C,q_D\) to prepare/deliver to each hospital.
- **Next morning:** the actual demands \(D_A,D_B,D_C,D_D\) are realised. Hospital \(i\) is fully served iff \(q_i \ge D_i\).
- A morning is fully successful only if **all four** hospitals are fully served.
- Unused packs return dirty and must be handled in future rounds; no recourse is possible for the current morning after demand is realised.

At the decision moment, the laundry knows the historical ranges, the uniformity/independence assumptions, the cost per pack, and the 90% service requirement. It does **not** know next morning’s demands.

### 2. Unknowns
Let
\[
D_A \sim \operatorname{Uniform}\{60,\dots,110\},\quad
D_B \sim \operatorname{Uniform}\{40,\dots,85\},
\]
\[
D_C \sim \operatorname{Uniform}\{95,\dots,160\},\quad
D_D \sim \operatorname{Uniform}\{30,\dots,70\},
\]
with the four demands mutually independent. The ranges are inclusive and integer-valued. The uncertainty is only in realized next-morning demand; distributions are known.

### 3. Decision variables
For each hospital \(i\in\{A,B,C,D\}\):
- \(q_i\): number of clean linen packs loaded for hospital \(i\) on the next morning’s round.
- Units: packs per morning.
- Domain: nonnegative integers. At optimum, \(L_i \le q_i \le U_i\), where \(L_i,U_i\) are the lower/upper demand bounds; below \(L_i\) gives zero service, and above \(U_i\) gives no extra service while increasing cost.
- Chosen each evening before demand is observed. The optimal stationary policy is a fixed set of \(q_i\)'s.

### 4. Requirements
- **Joint service requirement (firm):**
  \[
  \Pr(q_A\ge D_A,\ q_B\ge D_B,\ q_C\ge D_C,\ q_D\ge D_D)\ge 0.90.
  \]
  The text says: *“The contract requires that at least nine mornings out of ten be fully successful.”* This is a firm requirement.
- Integer pack loads: implicit from packs being integer units.
- Cost is to be minimised, not a constraint. The text says: *“at the lowest possible preparation cost.”*

### 5. Objective
Minimise preparation/delivery cost per morning:
\[
\min\; 4.10(q_A+q_B+q_C+q_D).
\]
Equivalently, since \(4.10>0\), minimise the total number of packs loaded:
\[
\min\; q_A+q_B+q_C+q_D.
\]

### 6. Model
For hospital \(i\), with lower bound \(L_i\), upper bound \(U_i\), and \(n_i=U_i-L_i+1\), define
\[
p_i(q_i)=
\begin{cases}
0, & q_i<L_i,\\[2mm]
\dfrac{q_i-L_i+1}{n_i}, & L_i\le q_i\le U_i,\\[2mm]
1, & q_i>U_i.
\end{cases}
\]
Because the four hospitals are independent,
\[
\Pr(\text{all fully served})=\prod_{i\in\{A,B,C,D\}} p_i(q_i).
\]
Thus the optimization model is
\[
\begin{aligned}
\min\quad & 4.10(q_A+q_B+q_C+q_D)\\
\text{s.t.}\quad
& \prod_{i\in\{A,B,C,D\}} p_i(q_i)\ge 0.9,\\
& q_i\in\mathbb Z_{\ge 0}, \quad i\in\{A,B,C,D\}.
\end{aligned}
\]

For the numerical solution, write \(m_i=q_i-L_i+1\), the number of demand values covered by load \(q_i\). Then
\[
q_i=L_i+m_i-1,
\]
and the service constraint is
\[
\prod_i \frac{m_i}{n_i}\ge 0.9
\quad\Longleftrightarrow\quad
\prod_i m_i \ge 0.9\,N,
\]
where
\[
N=(110-60+1)(85-40+1)(160-95+1)(70-30+1)
=51\cdot46\cdot66\cdot41=6{,}348{,}276.
\]
The required product is
\[
0.9N=5{,}713{,}448.4,
\]
so since \(\prod_i m_i\) is integer:
\[
\prod_i m_i\ge 5{,}713{,}449.
\]

Also,
\[
\sum_i q_i
=\sum_i (L_i-1)+\sum_i m_i
=(59+39+94+29)+\sum_i m_i
=221+\sum_i m_i.
\]
With \(\sum_i m_i=197\), the maximum possible product under the bounds \(m_A\le51,m_B\le46,m_C\le66,m_D\le41\) is at
\[
(m_A,m_B,m_C,m_D)=(51,46,59,41),
\]
giving
\[
51\cdot46\cdot59\cdot41=5{,}674{,}974<5{,}713{,}449.
\]
So \(\sum_i m_i\ge198\). The choice
\[
(m_A,m_B,m_C,m_D)=(51,46,60,41)
\]
has product
\[
51\cdot46\cdot60\cdot41=5{,}771{,}160\ge5{,}713{,}449,
\]
so the minimum total packs is
\[
221+198=419.
\]
This corresponds to
\[
q_A=60+51-1=110,\quad
q_B=40+46-1=85,
\]
\[
q_C=95+60-1=154,\quad
q_D=30+41-1=70.
\]
The resulting success probability is
\[
1\cdot1\cdot\frac{60}{66}\cdot1=\frac{10}{11}\approx0.90909\ge0.9.
\]

### 7. Code
```python
from math import prod

hospitals = [
    ("A", 60, 110),
    ("B", 40, 85),
    ("C", 95, 160),
    ("D", 30, 70),
]
cost_per_pack = 4.10
N = prod(U - L + 1 for _, L, U in hospitals)

best_key = None
best = None

for qA in range(60, 111):
    for qB in range(40, 86):
        for qC in range(95, 161):
            for qD in range(30, 71):
                qs = (qA, qB, qC, qD)
                ms = []
                for (_, L, U), q in zip(hospitals, qs):
                    m = max(0, min(q - L + 1, U - L + 1))
                    ms.append(m)

                numerator = prod(ms)  # service probability = numerator / N
                if 10 * numerator >= 9 * N:  # equivalent to probability >= 0.9
                    total = sum(qs)
                    # Min total packs; among ties, maximize success probability.
                    key = (total, -numerator)
                    if best_key is None or key < best_key:
                        best_key = key
                        best = (qs, numerator, total)

qs, numerator, total = best
decision = {name: q for (name, _, _), q in zip(hospitals, qs)}
objective = cost_per_pack * total
success_probability = numerator / N

print("Decision:", decision)
print("Total packs:", total)
print("Objective value (EUR/morning):", objective)
print("Success probability:", success_probability)
```

Running this gives:
```text
Decision: {'A': 110, 'B': 85, 'C': 154, 'D': 70}
Total packs: 419
Objective value (EUR/morning): 1717.9
Success probability: 0.9090909090909091
```

### 8. Answer
Load **110 packs for hospital A**, **85 for hospital B**, **154 for hospital C**, and **70 for hospital D**. This uses **419 packs per morning**, costing
\[
419\times 4.10=1717.90\text{ EUR per morning}.
\]
The joint success probability is
\[
\frac{10}{11}\approx 90.91\%,
\]
which meets the 90% contract requirement. Any total of 418 packs or fewer cannot meet the 90% joint service requirement.

```json
{
  "objective_value": 1717.9,
  "decision": { "A": 110, "B": 85, "C": 154, "D": 70 },
  "sense": "min",
  "model_class": "chance-constrained integer programming with independent discrete-uniform demand",
  "assumptions": [
    "Demand is integer-valued and uniformly distributed over each inclusive range.",
    "The four hospital demands are independent, and the same distribution applies each morning.",
    "A stationary daily loading policy is used, chosen before that morning's demand is observed.",
    "Loading beyond a hospital's maximum possible demand is dominated and never optimal.",
    "The 4.10 EUR cost is charged per pack loaded per morning; no separate unused-pack wash-cost coefficient is supplied.",
    "Ties in minimum cost are broken by maximizing joint success probability."
  ]
}
```