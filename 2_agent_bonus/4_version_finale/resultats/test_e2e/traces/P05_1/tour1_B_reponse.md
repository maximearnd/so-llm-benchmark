1. **Timeline**
   - Before the season: the cooperative chooses fixed contracted capacities for the northern run, hill run, valley run, and trunk run. At this time it knows the farm shares, the three possible weekly production cases and their probabilities, the plant capacity, and all costs, but it does not yet know the actual weekly output.
   - Each Monday morning: the actual weekly production level is observed, so the exact output of each farm is known.
   - After observing the week’s volumes: the cooperative organises collection, chooses how much of Fontbelle’s milk goes by the hill run versus the valley run, and ships all milk through the available runs subject to the contracted capacities and the plant’s weekly absorption limit.

2. **Unknowns**
   - Weekly total output is uncertain: dry \(48\) thousand L with probability \(0.25\), ordinary \(62\) with probability \(0.5\), wet \(75\) with probability \(0.25\).
   - Farm shares are fixed: Bruyeres and Darnac each \(20\%\); Combelle, Eyzac, Fontbelle, and Gazeau each \(15\%\).
   - Therefore northern output is \(55\%\) of total output and southern output is \(45\%\).
   - All costs and capacities are deterministic.

3. **Decision variables**
   - Before season, in thousand litres per week:
     - \(x_N\ge 0\): capacity on northern run.
     - \(x_H\ge 0\): capacity on hill run.
     - \(x_V\ge 0\): capacity on valley run.
     - \(x_T\ge 0\): capacity on trunk run.
   - Weekly recourse after observing scenario \(s\):
     - \(f_s\): thousand litres of Fontbelle milk assigned to the hill run in scenario \(s\), with \(0\le f_s\le 0.15Q_s\), where \(Q_s\) is total weekly output.

4. **Requirements**
   - All milk produced must be shipped to the plant. The text says: “Milk that is produced must reach the plant: there is no storage at the farms and no alternative buyer in the region.” This is a firm requirement.
   - The plant can absorb at most \(70,000\) litres per week. The text says: “The plant can absorb at most 70,000 litres per week.” This is a firm upper bound.
   - Each run cannot carry more than its contracted capacity. Capacity is fixed for the season: “that capacity is then fixed for the whole season.”
   - Fontbelle milk may be assigned to either southern run: “Fontbelle, in the middle, can go on either.”
   - Cost is the only objective; there are no stated soft penalties or shortages.

   These requirements conflict in a wet week: total production is \(75,000\) L, but all of it must reach a plant that can absorb at most \(70,000\) L.

5. **Objective**
   Minimise expected total weekly cost, including contracted capacity cost and expected weekly transport cost. Direction: minimisation.

6. **Model**
   Let \(s\in\{D,O,W\}\), with
   \[
   Q_D=48,\quad Q_O=62,\quad Q_W=75,\qquad
   p_D=0.25,\ p_O=0.5,\ p_W=0.25.
   \]
   The capacity model is:
   \[
   \min
   180x_N+220x_H+260x_V+340x_T
   +\sum_s p_s\bigl[
   12(0.55Q_s)+18(0.15Q_s+f_s)+22(0.30Q_s-f_s)+28(0.45Q_s)
   \bigr]
   \]
   subject to, for each scenario \(s\):
   \[
   0.55Q_s\le x_N,
   \]
   \[
   0.15Q_s+f_s\le x_H,
   \]
   \[
   0.30Q_s-f_s\le x_V,
   \]
   \[
   0.45Q_s\le x_T,
   \]
   \[
   0\le f_s\le 0.15Q_s,
   \]
   and the plant-capacity requirement
   \[
   Q_s\le 70.
   \]
   But for the wet scenario,
   \[
   Q_W=75>70,
   \]
   so the constraint \(Q_W\le 70\) is impossible. Hence the model is infeasible; no capacity vector can satisfy all firm requirements.

7. **Code**
```python
import numpy as np

Q = np.array([48.0, 62.0, 75.0])  # thousand L/week
p = np.array([0.25, 0.5, 0.25])

if np.any(Q > 70 + 1e-9):
    print("Infeasible:")
    print("Wet-week production = 75.0 thousand L > plant capacity = 70.0 thousand L.")
    print("All milk must reach the plant, with no storage or alternative buyer.")
    print("Therefore no capacity vector satisfies all firm requirements.")
    print("Decision: {}")
    print("Objective value: no finite optimum")
else:
    print("A feasible stochastic capacity problem could be solved here.")
```

8. **Answer**
   No feasible capacity plan exists. In a wet week the farms produce \(75,000\) litres, but the plant can absorb at most \(70,000\) litres, while all milk is required to reach the plant and cannot be stored or sold elsewhere. Therefore the cooperative cannot choose capacities that satisfy all stated firm requirements.

```json
{
  "objective_value": 0,
  "objective_label": "no finite optimum because the requirements are infeasible",
  "decision": {},
  "sense": "min",
  "model_class": "infeasible stochastic linear program",
  "assumptions": [
    "The scenario totals 48,000, 62,000, and 75,000 litres are treated as exact weekly production volumes for modelling.",
    "All produced milk must be delivered to the plant; no dumping, storage, or alternative buyer is allowed.",
    "The plant's 70,000 litre weekly absorption limit is a firm upper bound.",
    "Costs are per week and proportional to contracted capacity and volumes moved; season length would multiply all costs equally and does not affect feasibility."
  ]
}
```