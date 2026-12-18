1. **Timeline**
   - At the **start of the quarter**, before confirmed programmes are known, the director chooses how many subsonic and transonic slots to reserve. At this moment only the historical probability distribution of quarterly workloads is known.
   - Once the quarter starts, the actual numbers of confirmed subsonic and transonic tests are learned.
   - Given the reserved slots and realised demand, the laboratory then decides how to allocate reserved slots, which reserved slots remain unused, and which tests are subcontracted.
   - Costs are then realised: reservation costs, refunds for unused reserved slots, and subcontracting costs.

2. **Unknowns**
   - The uncertain quantity is the quarterly workload \((A,B)\), where \(A\) is subsonic tests and \(B\) is transonic tests.
   - Possible patterns:
     \[
     (12,6):0.30,\quad (12,10):0.20,\quad (18,6):0.20,\quad (18,10):0.30.
     \]

3. **Decision variables**
   - First-stage decisions, chosen at the start of the quarter before demand is known:
     - \(x_s \in \mathbb{Z}_{\ge 0}\): number of subsonic slots reserved.
     - \(x_t \in \mathbb{Z}_{\ge 0}\): number of transonic slots reserved.
   - Second-stage allocation variables, chosen after demand \((A_\omega,B_\omega)\) is learned for scenario \(\omega\):
     - \(r^S_\omega\): subsonic reserved slots used for subsonic tests.
     - \(r^T_{B,\omega}\): transonic reserved slots used for transonic tests.
     - \(r^T_{A,\omega}\): transonic reserved slots used for subsonic tests.
     - \(u^S_\omega\): unused subsonic reserved slots.
     - \(u^T_\omega\): unused transonic reserved slots.
     - \(z^S_\omega\): subsonic tests subcontracted.
     - \(z^T_\omega\): transonic tests subcontracted.

4. **Requirements**
   - Slot reservations must be nonnegative integers.
   - Reserved subsonic capacity accounting:
     \[
     r^S_\omega+u^S_\omega=x_s.
     \]
   - Reserved transonic capacity accounting:
     \[
     r^T_{B,\omega}+r^T_{A,\omega}+u^T_\omega=x_t.
     \]
   - Subsonic demand must be met by subsonic reserved slots, transonic reserved slots, or subcontracting:
     \[
     r^S_\omega+r^T_{A,\omega}+z^S_\omega=A_\omega.
     \]
   - Transonic demand must be met by transonic reserved slots or subcontracting; subsonic slots cannot run transonic tests:
     \[
     r^T_{B,\omega}+z^T_\omega=B_\omega.
     \]
   - These are firm feasibility requirements, not trade-offs. The trade-off is only how much capacity to reserve versus accepting refunds/subcontracting costs.

5. **Objective**
   - Minimise expected total quarterly cost, including reservation costs, refunds for unused reserved slots, and subcontracting costs.
   - Direction: minimisation.

6. **Model**
   Let \(\Omega\) be the four demand scenarios with probabilities \(p_\omega\), subsonic demand \(A_\omega\), and transonic demand \(B_\omega\).

   \[
   \begin{aligned}
   \min \quad &
   \sum_{\omega\in\Omega} p_\omega
   \left[
   1800x_s+2600x_t
   -600u^S_\omega
   -900u^T_\omega
   +4200z^S_\omega
   +5600z^T_\omega
   \right] \\
   \text{s.t.}\quad &
   r^S_\omega+u^S_\omega=x_s && \forall \omega,\\
   & r^T_{B,\omega}+r^T_{A,\omega}+u^T_\omega=x_t && \forall \omega,\\
   & r^S_\omega+r^T_{A,\omega}+z^S_\omega=A_\omega && \forall \omega,\\
   & r^T_{B,\omega}+z^T_\omega=B_\omega && \forall \omega,\\
   & x_s,x_t\in\mathbb{Z}_{\ge 0},\\
   & r^S_\omega,r^T_{B,\omega},r^T_{A,\omega},u^S_\omega,u^T_\omega,z^S_\omega,z^T_\omega
   \in\mathbb{Z}_{\ge 0} && \forall \omega.
   \end{aligned}
   \]

   Because transonic slots are more valuable for transonic tests than for subsonic tests, the optimal recourse uses reserved transonic slots first for transonic demand, then for any remaining subsonic demand not covered by subsonic slots.

7. **Code**
   ```python
   patterns = [
       (12, 6, 0.30),
       (12, 10, 0.20),
       (18, 6, 0.20),
       (18, 10, 0.30),
   ]

   def realized_cost(S, T, A, B):
       usedS = min(S, A)
       unusedS = S - usedS
       remA = A - usedS

       usedTB = min(T, B)
       remT = T - usedTB
       usedTA = min(remA, remT)

       subcontract_sub = remA - usedTA
       subcontract_trans = B - usedTB
       unusedT = remT - usedTA

       return (
           1800 * S + 2600 * T
           - 600 * unusedS
           - 900 * unusedT
           + 4200 * subcontract_sub
           + 5600 * subcontract_trans
       )

   def expected_cost(S, T):
       return sum(p * realized_cost(S, T, A, B) for A, B, p in patterns)

   best_cost, best_S, best_T = min(
       ((expected_cost(S, T), S, T) for S in range(31) for T in range(31)),
       key=lambda item: item[0]
   )

   print("Optimal expected quarterly cost:", best_cost)
   print("Subsonic slots to reserve:", best_S)
   print("Transonic slots to reserve:", best_T)
   ```

   The output is:
   ```text
   Optimal expected quarterly cost: 54560.0
   Subsonic slots to reserve: 14
   Transonic slots to reserve: 10
   ```

8. **Answer**
   The laboratory should reserve **14 subsonic slots** and **10 transonic slots** at the start of each quarter. This gives the lowest expected quarterly cost, **EUR 54,560**.

```json
{
  "objective_value": 54560,
  "decision": { "subsonic_slots": 14, "transonic_slots": 10 },
  "sense": "min",
  "model_class": "stochastic two-stage integer program with substitutable capacity",
  "assumptions": ["slots must be reserved in whole numbers", "the four quarterly workload patterns and their probabilities describe the relevant demand distribution", "unused reserved slots receive exactly the stated refunds", "all costs are linear and there are no additional operational constraints"]
}
```