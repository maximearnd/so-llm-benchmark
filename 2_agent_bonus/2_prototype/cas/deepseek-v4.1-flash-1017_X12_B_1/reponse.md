1. **Timeline**
   1. **Now, before the launch:** Velto chooses \(P\), the number of permanent agents. It knows agent costs, capacities, the possible launch outcomes, call demands, outcome probabilities, the 9 EUR penalty per unanswered call, and that at most 10 temporary agents can be hired later.
   2. **Launch occurs.** Calls begin over the quarter.
   3. **Two weeks after launch:** Velto learns the outcome: flop, moderate, or hit, and therefore the relevant total call demand \(Q_s\). It then chooses \(T_s\), the number of temporary agents to add for outcome \(s\), knowing \(P\) and \(s\).
   4. **End of quarter:** Agent costs and penalties for unanswered calls are realized.

2. **Unknowns**
   Let \(H\) be the hit probability. Then:
   \[
   P(F)=2P(H),\qquad P(M)=P(F)+P(H)=3P(H).
   \]
   Since the probabilities sum to 1:
   \[
   P(H)+2P(H)+3P(H)=6P(H)=1,
   \]
   so
   \[
   P(H)=\frac16,\quad P(F)=\frac13,\quad P(M)=\frac12.
   \]
   The uncertain demand is:
   \[
   Q_F=20{,}000,\quad Q_M=36{,}000,\quad Q_H=60{,}000.
   \]
   Equivalently, in units of 2,000-call capacity:
   \[
   d_F=10,\quad d_M=18,\quad d_H=30.
   \]

3. **Decision variables**
   - \(P\): number of permanent agents hired now.
     - Units: agents.
     - Domain: \(P\in\mathbb Z_{\ge 0}\).
     - Chosen now, before knowing the launch outcome.
   - \(T_F,T_M,T_H\): number of temporary agents added after observing flop, moderate, or hit respectively.
     - Units: agents.
     - Domain: \(T_s\in\{0,1,\dots,10\}\cap\mathbb Z\).
     - Chosen after the corresponding outcome is known.
   - Auxiliary \(U_s\): unanswered calls in outcome \(s\), in calls.
     - Domain: \(U_s\ge 0\).
     - Determined by demand and capacity.

4. **Requirements**
   - Permanent agents must be hired now: firm requirement, from “Permanent agents must be hired now.”
   - The agency can supply at most 10 temporary agents: firm requirement, from “The agency can supply at most 10 temporary agents.”
   - Each agent handles at most 2,000 calls: firm capacity constraint, from “Every agent, permanent or temporary, handles up to 2,000 calls over the quarter.”
   - Agent numbers are integer: implied by “agents,” so treated as a firm integer restriction.
   - Unanswered calls are allowed but penalized: trade-off, from “A call that nobody answers costs Velto 9 EUR on average,” and the objective is “lowest expected cost.”
   - Cost minimization is the objective, not a constraint: “Velto wants the lowest expected cost.”

5. **Objective**
   Minimize the expected total cost in EUR:
   \[
   \min \; 9000P+\mathbb E\!\left[14000T_s+9U_s\right].
   \]

6. **Model**
   Let \(s\in\{F,M,H\}\), with \(p_F=1/3,\ p_M=1/2,\ p_H=1/6\), and \(Q_F=20000,\ Q_M=36000,\ Q_H=60000\).
   \[
   \begin{aligned}
   \min\quad & 9000P+\sum_{s\in\{F,M,H\}}p_s\left(14000T_s+9U_s\right)\\
   \text{s.t.}\quad
   & U_s \ge Q_s-2000(P+T_s), && \forall s\\
   & U_s \ge 0, && \forall s\\
   & 0\le T_s\le 10, && T_s\in\mathbb Z,\ \forall s\\
   & P\in\mathbb Z_{\ge 0}.
   \end{aligned}
   \]
   Because the penalty is positive, the optimal \(U_s\) equals \(\max(0,Q_s-2000(P+T_s))\).

7. **Code**
   ```python
   from fractions import Fraction

   probs = {
       "flop": Fraction(1, 3),
       "moderate": Fraction(1, 2),
       "hit": Fraction(1, 6),
   }
   calls = {
       "flop": 20000,
       "moderate": 36000,
       "hit": 60000,
   }

   cap = 2000
   perm_cost = 9000
   temp_cost = 14000
   penalty = 9
   max_temp = 10

   max_units = max(calls.values()) // cap
   best = None

   for P in range(max_units + 1):
       total = perm_cost * P
       temps = {}
       details = {}

       for outcome, demand in calls.items():
           best_scenario = None

           for T in range(max_temp + 1):
               unanswered = max(0, demand - cap * (P + T))
               cost = temp_cost * T + penalty * unanswered

               if best_scenario is None or cost < best_scenario[0]:
                   best_scenario = (cost, T, unanswered)

           total += probs[outcome] * best_scenario[0]
           temps[outcome] = best_scenario[1]
           details[outcome] = best_scenario

       if best is None or total < best[0]:
           best = (total, P, temps, details)

   total_cost, P, temps, details = best
   print("Permanent agents:", P)
   print("Temporary after flop:", temps["flop"])
   print("Temporary after moderate:", temps["moderate"])
   print("Temporary after hit:", temps["hit"])
   print("Minimum expected cost (EUR):", float(total_cost))
   print("Exact expected cost:", total_cost)
   ```

   The optimal decision is \(P=18\), \(T_F=0\), \(T_M=0\), \(T_H=10\).  
   The minimum expected cost is
   \[
   9000(18)+\frac16\left[14000(10)+9(4000)\right]
   =162000+\frac{176000}{6}
   =\frac{574000}{3}
   \approx 191{,}333.33\text{ EUR}.
   \]

8. **Answer**
   Velto should hire **18 permanent agents now**.  
   After a flop, add **0 temporary agents**.  
   After a moderate launch, add **0 temporary agents**.  
   After a hit, add **10 temporary agents**.  
   The minimum expected total cost is approximately **191,333.33 EUR**.

```json
{
  "objective_value": 191333.33333333334,
  "objective_label": "minimum expected total cost for the launch quarter in EUR",
  "decision": {
    "permanent_agents": 18,
    "temporary_after_flop": 0,
    "temporary_after_moderate": 0,
    "temporary_after_hit": 10
  },
  "sense": "min",
  "model_class": "two-stage stochastic integer program with integer recourse",
  "assumptions": [
    "Temporary agents have the same 2,000-call capacity over the quarter as permanent agents, as stated in the problem.",
    "The launch outcome reveals the total call demand for the quarter two weeks after launch.",
    "Agent counts must be integer.",
    "Unanswered calls are allowed but cost 9 EUR each on average."
  ]
}
```