1. **Timeline**
   - Before October: choose September order \(q_0\), knowing all costs, prices, demand distributions, and that orders must be multiples of 10.
   - October–November: demand \(D_1\in\{300,500\}\) occurs. Sales are \(\min(q_0,D_1)\); any unmet demand is lost. Leftover \(I_1=(q_0-D_1)^+\) is carried forward at 8 EUR per jacket.
   - End November: after observing October–November sales and leftover inventory, choose December–January order \(q_2\), knowing \(D_1\) and \(I_1\).
   - December–January: demand \(D_2\in\{500,800\}\) occurs, with distribution depending on \(D_1\). Sales are \(\min(I_1+q_2,D_2)\). Leftover \(I_2=(I_1+q_2-D_2)^+\) is carried forward at 8 EUR per jacket.
   - End January: after observing December–January sales and leftover, choose February order \(q_3\), knowing \(D_2\) and \(I_2\).
   - February: demand \(D_3\in\{200,400\}\) occurs, with distribution depending on \(D_2\). Sales are \(\min(I_2+q_3,D_3)\). Any leftover is sold to outlet at 15 EUR each.

2. **Unknowns**
   - \(D_1=500\) with probability \(0.4\), otherwise \(D_1=300\).
   - If \(D_1=500\), \(P(D_2=800)=0.7\); if \(D_1=300\), \(P(D_2=800)=0.3\).
   - If \(D_2=800\), \(P(D_3=400)=0.6\); if \(D_2=500\), \(P(D_3=400)=0.3\).

3. **Decision variables**
   - \(q_0\in\{0,10,20,\dots\}\): September order, chosen before any demand.
   - \(q_2(D_1)\in\{0,10,20,\dots\}\): end-November order, chosen after observing \(D_1\) and therefore \(I_1\).
   - \(q_3(D_2,I_2)\in\{0,10,20,\dots\}\): end-January order, chosen after observing \(D_2\) and \(I_2\).

4. **Requirements**
   - Orders must be multiples of 10: firm requirement, quoted “Orders are placed in multiples of 10 jackets.”
   - Unmet demand is lost: firm, quoted “A customer who finds no jacket leaves and does not come back.”
   - Leftover inventory can be carried forward, but at cost: traded off in objective, quoted “storage cost of 8 EUR per jacket carried over.”
   - End-of-February leftovers are salvaged: traded off in objective, quoted “goes to an outlet for 15 EUR per jacket.”
   - The objective is to maximize expected profit.

5. **Objective**
   Maximize expected total seasonal profit in EUR:
   \[
   \text{sales revenue} + \text{outlet salvage} - \text{order costs} - \text{storage costs}.
   \]

6. **Model**
   Let \(V_3(I,p)\) be optimal expected February profit given starting inventory \(I\) before the February order, where \(p=P(D_3=400)\). With the given costs, the optimal February policy is to bring inventory up to 200 only if \(I<200\), and otherwise order 0. Thus
   \[
   V_3(I,p)=
   \begin{cases}
   6000+70I, & I\le 200,\\
   (15+85p)I+17000(1-p), & 200\le I\le 400,\\
   15I+17000(1+p), & I\ge 400.
   \end{cases}
   \]
   For December–January, if \(r=P(D_2=800)\), the optimal total availability is
   \[
   S^*=\max(I,800)\quad\text{if }r=0.7,
   \qquad
   S^*=\max(I,700)\quad\text{if }r=0.3.
   \]
   The full optimization is
   \[
   \max_{q_0\in 10\mathbb Z_{\ge0}}
   -40q_0+
   \mathbb E_{D_1}\left[
   100\min(q_0,D_1)-8(q_0-D_1)^+
   +V_2((q_0-D_1)^+,r(D_1))
   \right],
   \]
   where \(V_2\) is computed by the backward recursion using \(V_3\) above.

7. **Code**
```python
step = 10

def v3(I, p):
    # p = P(D3 = 400)
    if I <= 200:
        return 6000 + 70 * I
    elif I <= 400:
        return (15 + 85 * p) * I + 17000 * (1 - p)
    else:
        return 15 * I + 17000 * (1 + p)

def stage2(I, r):
    # r = P(D2 = 800)
    target = 800 if r == 0.7 else 700
    S = max(I, target)
    q2 = S - I
    value = -55 * q2
    for D2, prob in [(500, 1 - r), (800, r)]:
        sold = min(S, D2)
        J = max(S - D2, 0)
        p3 = 0.6 if D2 == 800 else 0.3
        value += prob * (100 * sold - 8 * J + v3(J, p3))
    return value, q2

def total_profit(q0):
    value = -40 * q0
    for D1, prob, r in [(500, 0.4, 0.7), (300, 0.6, 0.3)]:
        sold1 = min(q0, D1)
        I1 = max(q0 - D1, 0)
        v2, _ = stage2(I1, r)
        value += prob * (100 * sold1 - 8 * I1 + v2)
    return value

best_value = None
best_q0 = None

for q0 in range(0, 3001, step):
    value = total_profit(q0)
    if best_value is None or value > best_value:
        best_value = value
        best_q0 = q0

q2_if_500 = stage2(max(best_q0 - 500, 0), 0.7)[1]
q2_if_300 = stage2(max(best_q0 - 300, 0), 0.3)[1]

print("September order:", best_q0)
print("End-Nov order if Oct-Nov demand was 500:", q2_if_500)
print("End-Nov order if Oct-Nov demand was 300:", q2_if_300)
print("Expected maximum profit:", best_value)
```

Output:
```text
September order: 1100
End-Nov order if Oct-Nov demand was 500: 200
End-Nov order if Oct-Nov demand was 300: 0
Expected maximum profit: 62091.0
```

8. **Answer**
   Nordkap Outfitters should order **1100 jackets in September**. At the end of November:
   - if October–November demand was **500**, order **200 more jackets**;
   - if October–November demand was **300**, order **0 more jackets**.

   The optimal expected seasonal profit is **62,091 EUR**.

```json
{
  "objective_value": 62091,
  "objective_label": "maximum expected seasonal profit in EUR",
  "decision": {
    "September_order": 1100,
    "end_November_order_if_Oct_Nov_demand_500": 200,
    "end_November_order_if_Oct_Nov_demand_300": 0
  },
  "sense": "max",
  "model_class": "finite-horizon stochastic dynamic inventory program with discrete Markov demand and multiples of 10",
  "assumptions": [
    "Storage cost of 8 EUR is charged each time leftover jackets are carried from one selling period to the next.",
    "Unmet demand is lost and cannot be backlogged.",
    "Order quantities are nonnegative integer multiples of 10 jackets.",
    "Leftover jackets after February are salvaged at 15 EUR each with no further storage cost."
  ]
}
```