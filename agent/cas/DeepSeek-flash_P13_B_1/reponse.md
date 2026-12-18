1. **Timeline**
   - Before any testing, the consultancy decides how many samples to put into each pooled batch.
   - It partitions the 1,000 samples into batches of that size, possibly with one smaller final remainder batch.
   - It submits each mixture for one analysis and learns whether the mixture is clean or positive.
   - If a mixture is clean, it declares every sample in that batch clean; no individual tests are needed.
   - If a mixture is positive, it submits every sample in that batch for an individual analysis, learns each final status, and then declares them clean or contaminated.
   - No further adaptive pooling is allowed by the stated protocol.

2. **Unknowns**
   - For each plot, the true status is unknown: contaminated with probability \(p=0.05\), clean with probability \(q=0.95\).
   - Statuses are independent, because the problem states one plot tells you nothing about its neighbours.
   - Hence a pooled batch of size \(k\) is clean with probability \(q^k\), and positive with probability \(1-q^k\).
   - The total number of analyses is therefore random until the mixture results are known.

3. **Decision variables**
   - \(k\): number of samples mixed into one full batch.
   - Units: samples per batch.
   - Domain: integer \(1 \le k \le 1000\).
   - Chosen before any analyses are performed.
   - The remainder is fixed as \(r=1000 \bmod k\), with full batches \(m=\lfloor 1000/k\rfloor\).

4. **Requirements**
   - Every sample must eventually be declared clean or contaminated: “Each sample must eventually be declared either clean or contaminated.” This is firm.
   - If a mixture is clean, all samples in it are clean and no further work is needed: firm rule.
   - If a mixture is positive, all samples in it must be individually analyzed: “all of them then have to be analysed individually.” This is firm.
   - The laboratory charges per analysis, whether a mixture or a single sample. This is the cost accounting rule.
   - The expected contamination rate is about 5% and contamination is independent between plots. This is the data/model assumption.
   - The objective is to “keep the expected number of analyses as low as possible.” This is the optimization criterion.

5. **Objective**
   - Minimize the expected total number of analyses.
   - Equivalently, minimize \(46 \times\) expected analyses in EUR, since 46 EUR per analysis is a positive constant and does not change the optimal batch size.

6. **Model**
   Let \(N=1000\), \(p=0.05\), \(q=1-p=0.95\). For batch size \(s\), define
   \[
   g(s)=
   \begin{cases}
   0, & s=0,\\
   1, & s=1,\\
   1+s(1-q^s), & s\ge 2.
   \end{cases}
   \]
   The \(1\) is the pooled analysis. With probability \(1-q^s\) the pool is positive, and then \(s\) additional individual analyses are required.

   For a chosen integer batch size \(k\),
   \[
   m=\left\lfloor \frac{1000}{k}\right\rfloor,\qquad r=1000-mk,
   \]
   so the expected number of analyses is
   \[
   F(k)=m\,g(k)+g(r).
   \]
   The optimization problem is
   \[
   \min_{k\in\{1,\dots,1000\}} F(k).
   \]
   For \(k=5\), \(m=200\), \(r=0\), and
   \[
   F(5)=200\left(1+5(1-0.95^5)\right)
       =200(2.1310953125)
       =426.2190625.
   \]
   The expected invoice cost is
   \[
   46 \times 426.2190625 = 19606.076875\text{ EUR}.
   \]

7. **Code**
```python
N = 1000
p = 0.05
q = 1.0 - p
cost_per_analysis = 46.0

def expected_batch_analyses(s):
    if s == 0:
        return 0.0
    if s == 1:
        return 1.0
    return 1.0 + s * (1.0 - q**s)

def expected_total_analyses(k):
    m, r = divmod(N, k)
    return m * expected_batch_analyses(k) + expected_batch_analyses(r)

best_k = min(range(1, N + 1), key=expected_total_analyses)
best_analyses = expected_total_analyses(best_k)

print("samples_per_batch =", best_k)
print("expected_analyses =", best_analyses)
print("expected_cost_eur =", cost_per_analysis * best_analyses)
```

Output:
```text
samples_per_batch = 5
expected_analyses = 426.2190625
expected_cost_eur = 19606.076875
```

8. **Answer**
   The consultancy should mix **5 samples per batch**. This gives an expected \(426.2190625\) analyses, equivalent to an expected invoice of about \(19{,}606.08\) EUR.

```json
{
  "objective_value": 426.2190625,
  "decision": { "samples_per_batch": 5 },
  "sense": "min",
  "model_class": "Dorfman group-testing integer expected-cost model",
  "assumptions": [
    "Contamination statuses are independent with probability 0.05.",
    "A fixed batch size is used for every full batch; any final remainder is tested as one smaller batch.",
    "For a positive pooled test, all samples in the pool are individually analyzed, as required.",
    "A single-sample initial test counts as one analysis and is not retested.",
    "objective_value is the expected number of analyses; expected invoice cost is 46 times this value."
  ]
}
```