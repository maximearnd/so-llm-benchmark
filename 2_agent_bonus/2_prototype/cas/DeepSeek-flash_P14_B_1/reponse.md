1. **Timeline**
   - Before the ship leaves: the logistics officer chooses \(B\), the cubic metres of bottled water to load. At this moment the officer knows the cost figures, the fixed consumption \(D=520\), and the probability distribution of the melter output \(M\).
   - During the season: weather and available diesel determine the actual melter output \(M\).
   - Season end: demand \(D=520\) is met from \(B+M\). If \(B+M<D\), an emergency airdrop supplies the shortfall. If bottled water remains unused, it is carried over and valued at 120 EUR/m\(^3\).

2. **Unknowns**
   - \(M\in\{180,240,300,340\}\) with probabilities
     \[
     P(M=180)=0.15,\quad P(240)=0.30,\quad P(300)=0.35,\quad P(340)=0.20.
     \]
   - Demand is firm at \(D=520\).
   - Shortfall and unused bottled water are deterministic functions of the chosen \(B\) and the realized \(M\).

3. **Decision variables**
   - \(B\): cubic metres of bottled water loaded before departure, in m\(^3\), with \(B\ge 0\). Chosen before \(M\) is observed.
   - For the no-airdrop requirement, \(B\) must satisfy \(B\ge 520-\min M=340\).

4. **Requirements**
   - Consumption is firm: “the base consumes 520 cubic metres over the season, and that figure is firm.”
   - Shortfalls are allowed only via emergency airdrop: “the only remedy is an emergency airdrop.”
   - No-airdrop option: “so that no airdrop is ever needed, whatever the melter delivers” means \(B\ge 340\).
   - Unused bottled water has value 120 EUR/m\(^3\): “counts as worth 120 EUR per cubic metre.”
   - The “week of disrupted operations” from an airdrop is mentioned but not monetized, so it is not included in the monetary objective.

5. **Objective**
   - Minimize expected total monetary cost:
     \[
     \min_B \; E[C(B,M)],
     \]
     where cost includes bottled purchase, melter fuel, emergency airdrop cost, and credit for unused bottled water.
   - Separately determine the minimum \(B\) such that no airdrop is ever needed.

6. **Model**
   Let
   \[
   R(M)=520-M
   \]
   be the amount of bottled water needed after using melted water. For a given \(B,M\),
   \[
   \text{shortfall}=\max(0,R(M)-B),
   \]
   \[
   \text{unused bottled}=\max(0,B-R(M)).
   \]
   The scenario cost is
   \[
   C(B,M)=310B+95M+1200\max(0,R(M)-B)-120\max(0,B-R(M)).
   \]
   The expected cost is
   \[
   E[C(B)] = \sum_m p_m C(B,m).
   \]
   The no-airdrop requirement is
   \[
   B \ge \max_m (520-m)=520-180=340.
   \]
   The expected-cost minimization gives:
   \[
   B^*=280\text{ m}^3.
   \]
   At \(B=280\), expected cost is \(118{,}520\) EUR.  
   At the no-airdrop level \(B=340\), expected cost is \(120{,}200\) EUR.  
   Thus the no-airdrop option costs \(120{,}200-118{,}520=1{,}680\) EUR more in expected monetary terms.

7. **Code**
```python
D = 520
melter = [(180, 0.15), (240, 0.30), (300, 0.35), (340, 0.20)]
c_bottle = 310
c_melt = 95
c_airdrop = 1200
value_leftover = 120

def cost(B, M):
    required_bottle = D - M
    shortage = max(0, required_bottle - B)
    leftover_bottle = max(0, B - required_bottle)
    return (c_bottle * B + c_melt * M
            + c_airdrop * shortage
            - value_leftover * leftover_bottle)

def expected_cost(B):
    return sum(p * cost(B, M) for M, p in melter)

B_no_airdrop = max(D - M for M, _ in melter)
candidates = sorted({0.0, B_no_airdrop, *[D - M for M, _ in melter]})
B_opt = min(candidates, key=expected_cost)

print("No-airdrop B:", B_no_airdrop)
print("No-airdrop expected cost:", expected_cost(B_no_airdrop))
print("Expected-cost optimal B:", B_opt)
print("Optimal expected cost:", expected_cost(B_opt))
print("Extra cost no-airdrop vs optimal:", expected_cost(B_no_airdrop) - expected_cost(B_opt))
```

Output:
```text
No-airdrop B: 340
No-airdrop expected cost: 120200.0
Expected-cost optimal B: 280
Optimal expected cost: 118520.0
Extra cost no-airdrop vs optimal: 1680.0
```

8. **Answer**
   - To guarantee no airdrop for any possible melter output, load \(340\ \mathrm{m^3}\) of bottled water.
   - To minimize expected monetary cost, load \(280\ \mathrm{m^3}\) of bottled water.
   - The no-airdrop option has expected cost \(120{,}200\) EUR, while the expected-cost optimum has expected cost \(118{,}520\) EUR. The no-airdrop option costs \(1{,}680\) EUR more in expectation, but it eliminates the 15% chance of a 60 m\(^3\) shortfall and its associated disruption.
   - Therefore, for the stated monetary objective, the recommended load is \(280\ \mathrm{m^3}\).

```json
{
  "objective_value": 118520.0,
  "decision": {
    "bottled_water_m3": 280,
    "no_airdrop_bottled_water_m3": 340,
    "no_airdrop_expected_cost_eur": 120200.0,
    "extra_expected_cost_no_airdrop_vs_optimal_eur": 1680.0
  },
  "sense": "min",
  "model_class": "single-period stochastic inventory with random melt yield, emergency recourse, and salvage value",
  "assumptions": [
    "Bottled water is chosen before the melter output is observed.",
    "The stated melter output is produced and its fuel cost is incurred regardless of whether all melted water is needed.",
    "When total supply exceeds consumption, melted water is used first and unused bottled water is carried over with value 120 EUR/m3.",
    "The non-monetary week of disrupted operations from an airdrop is not monetized in the cost objective.",
    "Bottled water quantity may be treated as continuous; the optimum is unchanged if integer cubic metres are required."
  ]
}
```