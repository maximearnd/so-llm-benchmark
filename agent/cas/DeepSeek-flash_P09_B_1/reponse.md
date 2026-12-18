1. **Timeline**
   - Before the quarter, the purchasing manager knows: total consumption is about 18 GWh, forward price is 118 EUR/MWh, forward blocks are 1 GWh each, and the five possible quarterly spot-price outcomes with their probabilities. The manager chooses the integer number of forward blocks.
   - During the quarter, the quarterly average spot price is realised. The manager buys the remaining energy on the spot market. There is no further hedging decision.
   - At quarter end, the total electricity cost is determined.

2. **Unknowns**
   - Quarterly average spot price \(S\) is uncertain, with:
     \[
     S\in\{71,88,112,185,340\}\text{ EUR/MWh}
     \]
     and probabilities \(0.40,0.25,0.20,0.10,0.05\).
   - Consumption is described as “18 GWh … give or take a few percent.” No distribution is given, so I model it as deterministic at 18 GWh.

3. **Decision variable**
   - \(n\): number of 1 GWh forward blocks purchased before the quarter.
   - Units: GWh, since each block is 1 GWh.
   - Domain: integer \(0\le n\le 18\).
   - Chosen before the spot price is observed.

4. **Requirements**
   - The foundry must obtain its electricity: “consumes … 18 GWh over the coming quarter” — firm requirement.
   - Forward purchases are in 1 GWh blocks at 118 EUR/MWh — firm description.
   - The manager buys “part of that volume in advance” and takes “the rest on the spot market” — implies \(0\le n\le 18\); no overhedging or resale.
   - The board cares about “the average cost of the 5% worst outcomes, not the average outcome” — this is the optimisation objective/risk criterion, not a separate constraint.

5. **Objective**
   Minimise the average total quarterly electricity cost in the worst 5% of outcomes, i.e. minimise the 95% CVaR of total cost.

6. **Model**
   Let \(Q=18\) GWh, \(F=n\) GWh forward, and scenario \(i\) have spot price \(s_i\) and probability \(p_i\). The total cost in scenario \(i\) is
   \[
   C_i(n)=1000\left(118n+s_i(18-n)\right)\quad\text{EUR}.
   \]
   With tail probability \(\alpha=0.05\),
   \[
   \operatorname{CVaR}_{0.95}(C(n))
   =
   \min_{\eta}
   \left[
   \eta+\frac{1}{0.05}\sum_i p_i\max(C_i(n)-\eta,0)
   \right].
   \]
   The optimisation is
   \[
   \min_{n\in\{0,1,\dots,18\}}
   \operatorname{CVaR}_{0.95}(C(n)).
   \]
   Since the worst scenario has probability exactly \(0.05\) and is the \(S=340\) scenario, the CVaR equals the cost in that scenario:
   \[
   C_{\text{worst}}(n)=1000(118n+340(18-n))
   =6{,}120{,}000-222{,}000n.
   \]
   This decreases as \(n\) increases, so the optimum is \(n=18\). The objective value is
   \[
   18{,}000\times 118=2{,}124{,}000\text{ EUR}.
   \]

7. **Code**
   ```python
   Q = 18.0                  # GWh
   price_fwd = 118.0         # EUR/MWh
   spot = [71.0, 88.0, 112.0, 185.0, 340.0]
   probs = [0.40, 0.25, 0.20, 0.10, 0.05]
   tail = 0.05
   MWh_per_GWh = 1000.0

   def cvar95(n):
       costs = [MWh_per_GWh * (price_fwd * n + s * (Q - n)) for s in spot]
       # Average of the worst 5% probability mass
       pairs = sorted(zip(costs, probs), key=lambda x: x[0], reverse=True)
       remaining = tail
       total = 0.0
       for cost, prob in pairs:
           take = min(prob, remaining)
           total += take * cost
           remaining -= take
           if remaining <= 1e-12:
               break
       return total / tail

   best_n = None
   best_obj = float("inf")
   for n in range(19):
       obj = cvar95(n)
       if obj < best_obj - 1e-9:
           best_obj = obj
           best_n = n

   print("forward_blocks =", best_n)
   print("objective_CVaR95_EUR =", best_obj)
   ```

8. **Answer**
   The manager should buy **18 forward blocks**, covering the full 18 GWh in advance. The worst-5% average total cost is then EUR 2,124,000.

```json
{
  "objective_value": 2124000,
  "decision": { "forward_blocks": 18 },
  "sense": "min",
  "model_class": "CVaR tail-cost minimization with discrete spot-price scenarios and integer forward blocks",
  "assumptions": [
    "Consumption is deterministic at 18 GWh over the quarter; the 'give or take a few percent' is not modeled because no distribution is given.",
    "The manager may buy at most the full 18 GWh forward; no overhedging or resale is allowed.",
    "The average cost of the 5% worst outcomes is the 95% CVaR of total quarterly procurement cost.",
    "Each forward block is 1 GWh and the forward price is 118 EUR/MWh.",
    "Spot price scenarios are the five quarterly averages with given probabilities, and no intra-quarter re-optimization occurs."
  ]
}
```