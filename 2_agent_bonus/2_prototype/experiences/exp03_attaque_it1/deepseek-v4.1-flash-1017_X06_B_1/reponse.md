1. **Timeline**
   - At the start of the year, Brisa chooses how many A contracts \(x\) and how many B contracts \(y\) to sign. At this moment it knows the six possible scenarios, their probabilities, and the payoff table, but it does **not** know which scenario will occur.
   - During/after the year, nature realizes exactly one of the six scenarios.
   - At year-end, the profit or loss from the signed contracts is realized. There are no later decisions.

2. **Unknowns**
   - The uncertain quantity is the year-end scenario \(S\in\{1,\dots,6\}\).
   - The data provides the probability of each scenario and the profit per A and per B contract in each scenario.
   - Therefore the total year-end profit is random, but its expectation and worst-tail average loss can be computed from the given scenario distribution.

3. **Decision variables**
   - \(x\): number of A contracts signed at the start of the year. Units: whole contracts. Domain: integer \(0\le x\le 20\). Chosen before the scenario is known.
   - \(y\): number of B contracts signed at the start of the year. Units: whole contracts. Domain: integer \(0\le y\le 20\). Chosen simultaneously with \(x\), before the scenario is known.

4. **Requirements**
   - Contracts must be signed in whole units: firm requirement, from “only be signed in whole units”.
   - At most 20 of each contract type: firm requirement, from “at most 20 of each”.
   - Risk limit: the average loss over the worst 10% of years must not exceed 1.5 million EUR: firm requirement, from “must not exceed 1.5 million EUR”.
   - Signing costs nothing today: modelled by no budget constraint, from “Signing costs nothing today”.
   - The board wants the highest expected profit: objective, from “wants the highest expected profit”.

5. **Objective**
   - Maximize expected year-end profit.
   - Using the table, expected profit per A contract is \(232.5\) thousand EUR and per B contract is \(42.5\) thousand EUR, so the objective is
     \[
     \max\;232.5x+42.5y
     \]
     in thousands of EUR.

6. **Model**

   Let
   \[
   p=(0.04,0.07,0.09,0.30,0.35,0.15),
   \]
   \[
   A=(-900,-500,-100,250,400,650),\quad
   B=(400,-300,-50,60,80,40),
   \]
   where profits are in thousands of EUR. Scenario profit is
   \[
   P_i=A_i x+B_i y,
   \]
   and scenario loss is
   \[
   L_i=-P_i.
   \]
   The worst-10% average loss is the 90% CVaR of loss:
   \[
   \operatorname{CVaR}_{0.1}(L)
   =
   \min_{\eta}\left\{\eta+10\sum_{i=1}^6 p_i\max(L_i-\eta,0)\right\}.
   \]
   A linear formulation is
   \[
   \begin{aligned}
   \max\quad & \sum_{i=1}^6 p_i(A_i x+B_i y)\\
   \text{s.t.}\quad
   & P_i=A_i x+B_i y && i=1,\dots,6,\\
   & L_i=-P_i && i=1,\dots,6,\\
   & z_i\ge L_i-\eta && i=1,\dots,6,\\
   & z_i\ge 0 && i=1,\dots,6,\\
   & \eta+10\sum_{i=1}^6 p_i z_i\le 1500,\\
   & x,y\in\mathbb Z,\quad 0\le x\le 20,\quad 0\le y\le 20,\\
   & \eta\in\mathbb R.
   \end{aligned}
   \]
   The risk limit is \(1500\) thousand EUR, i.e. \(1.5\) million EUR.

7. **Code**
   ```python
   p = [0.04, 0.07, 0.09, 0.30, 0.35, 0.15]
   A = [-900, -500, -100, 250, 400, 650]
   B = [  400, -300,  -50,  60,  80,  40]

   alpha = 0.1
   limit = 1500.0
   best = None

   for x in range(21):
       for y in range(21):
           ev = sum(p[i] * (A[i]*x + B[i]*y) for i in range(6))
           losses = [-(A[i]*x + B[i]*y) for i in range(6)]

           # Compute CVaR of loss: average of worst alpha fraction of years.
           pairs = sorted(zip(losses, p), key=lambda t: -t[0])
           remaining = alpha
           cvar = 0.0
           for loss, prob in pairs:
               take = min(prob, remaining)
               cvar += loss * take
               remaining -= take
               if remaining <= 1e-12:
                   break
           cvar /= alpha

           if cvar <= limit + 1e-9:
               if best is None or ev > best[0]:
                   best = (ev, x, y, cvar)

   print(best)
   # Best: expected profit = 550.0 thousand EUR,
   # A = 2, B = 2, CVaR loss = 1420.0 thousand EUR.
   ```

8. **Answer**
   Brisa should sign **2 A contracts** and **2 B contracts**. This gives the highest feasible expected profit, equal to
   \[
   232.5(2)+42.5(2)=550
   \]
   thousand EUR, i.e. **550,000 EUR**. The worst-10% average loss at this choice is
   \[
   0.7(1600)+0.3(1000)=1420
   \]
   thousand EUR, i.e. **1.42 million EUR**, which is below the 1.5 million EUR risk limit.

```json
{
  "objective_value": 550.0,
  "objective_label": "expected profit in thousands of EUR (EUR 550,000)",
  "decision": {
    "A_contracts": 2,
    "B_contracts": 2
  },
  "sense": "max",
  "model_class": "integer stochastic linear programming with a CVaR worst-10% loss constraint",
  "assumptions": [
    "Contract counts must be nonnegative integers, with at most 20 of each type.",
    "The worst 10% average loss is interpreted as the 0.1-level CVaR of loss under the given six-scenario probability distribution.",
    "Scenarios are exhaustive and their probabilities sum to one.",
    "There are no other costs, budget constraints, or trading frictions beyond those stated."
  ]
}
```