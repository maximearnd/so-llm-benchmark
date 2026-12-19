### 1. Timeline

- **Before winter:** Lakeline chooses the number of extra maintenance crews \(c\) and the number of spare engines \(s\).
  - Known at this moment: 4 ferries; each extra crew changes each ferry’s breakdown probability by factor \(0.6\); costs are \(20{,}000\) per crew, \(35{,}000\) per spare engine, and \(160{,}000\) per charter; breakdowns are independent; a ferry breaks down at most once.
  - Unknown at this moment: which ferries break down during the winter, and how many total breakdowns occur.
- **During winter:** Each ferry independently either breaks down once or not. When a breakdown occurs, a spare engine is used if one remains. If no spare remains, that ferry must be replaced by a chartered boat for the rest of winter.
  - No further optimization decision arises: using available spares is mandatory/beneficial, and chartering when no spare remains is required.

### 2. Unknowns

Let \(c\) be the chosen number of extra crews. Then each ferry’s breakdown probability is

\[
p(c)=0.40(0.60)^c.
\]

Let

\[
X \sim \mathrm{Binomial}(4,p(c))
\]

be the total number of ferry breakdowns during winter. The number of required charters is

\[
\max(X-s,0)=\max(X-s,0),
\]

where \(s\) is the chosen number of spare engines.

### 3. Decision variables

- \(c \in \mathbb{Z}_{\ge 0}\): number of extra maintenance crews hired before winter. Units: crews.
- \(s \in \mathbb{Z}_{\ge 0}\): number of spare engines bought before winter. Units: engines. Buying more than 4 is never useful because at most 4 ferries can break down.

Both decisions are made before any breakdown outcomes are known.

### 4. Requirements

- \(c\) and \(s\) must be nonnegative integers. This is a firm structural requirement.
- A ferry can break down at most once: “A ferry can break down at most once in the winter.” Firm.
- Each spare engine covers exactly one breakdown: “each spare covers one breakdown.” Firm.
- If a ferry breaks down and no spare is left, Lakeline “must charter a replacement boat.” Firm.
- Costs are trade-offs to be optimized: crews cost \(20{,}000\) EUR each, spare engines cost \(35{,}000\) EUR each, and charters cost \(160{,}000\) EUR each. These enter the expected cost objective.

### 5. Objective

Minimize expected total winter cost:

\[
\min_{c,s} \mathbb{E}\left[20{,}000c + 35{,}000s + 160{,}000\max(X-s,0)\right],
\]

where \(X\sim\mathrm{Binomial}(4,0.4(0.6)^c)\). The direction is **minimization**.

### 6. Model

\[
\begin{aligned}
\min_{c,s} \quad
& 20{,}000c + 35{,}000s
+160{,}000\sum_{k=s+1}^{4}(k-s)
\binom{4}{k}p(c)^k(1-p(c))^{4-k},\\
\text{subject to}\quad
& c \in \mathbb{Z}_{\ge 0},\\
& s \in \{0,1,2,3,4\},\\
& p(c)=0.4(0.6)^c.
\end{aligned}
\]

### 7. Python code

```python
import math

def pmf(k, c):
    p = 0.4 * (0.6 ** c)
    return math.comb(4, k) * (p ** k) * ((1 - p) ** (4 - k))

def expected_cost(c, s):
    charter_expected = sum((k - s) * pmf(k, c) for k in range(s + 1, 5))
    return 20000 * c + 35000 * s + 160000 * charter_expected

best_cost = float("inf")
best_c = None
best_s = None

# c=5 already costs 100,000 in crews alone, above the best found below,
# but enumerating a bit more is harmless.
for c in range(0, 20):
    for s in range(0, 5):
        cost = expected_cost(c, s)
        if cost < best_cost:
            best_cost = cost
            best_c = c
            best_s = s

print("Optimal extra maintenance crews:", best_c)
print("Optimal spare engines:", best_s)
print("Minimum expected winter cost (EUR):", best_cost)
```

The optimal choices are:

- extra maintenance crews: \(2\)
- spare engines: \(1\)
- minimum expected winter cost: approximately \(93{,}064.33\) EUR.

### 8. Answer

Lakeline should hire **2 extra maintenance crews** and buy **1 spare engine**. This gives an expected winter cost of about **93,064.33 EUR**.

```json
{
  "objective_value": 93064.32731136,
  "objective_label": "minimum expected winter cost in EUR",
  "decision": {
    "extra_maintenance_crews": 2,
    "spare_engines": 1
  },
  "sense": "min",
  "model_class": "integer stochastic optimization with binomial breakdowns",
  "assumptions": [
    "Unused spare engines have no salvage or resale value.",
    "Each breakdown beyond the available spare engines requires exactly one chartered replacement boat costing 160,000 EUR.",
    "Extra crews reduce each ferry breakdown probability multiplicatively by 0.6 per crew.",
    "Breakdowns are independent and each ferry can break down at most once."
  ]
}
```