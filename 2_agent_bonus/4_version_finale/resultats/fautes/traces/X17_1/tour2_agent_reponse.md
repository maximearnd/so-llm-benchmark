## Corrected demand construction

On sold-out games, observed “Portions sold” equals cooked quantity, not total demand. The queue count records additional unmet demand. Since nobody else came after selling out, total demand on sold-out games is:

\[
\text{Demand}=\text{Portions sold}+\text{Customers still in queue}.
\]

On non-sold-out games, all arriving customers were served, so demand equals portions sold.

Corrected demand observations:

\[
\begin{aligned}
&240,\ 310,\ 275,\ 360,\ 220,\ 330,\\
&295,\ 380,\ 260,\ 345,\ 300,\ 405.
\end{aligned}
\]

Each is treated as equally likely, with probability \(1/12\).

## Corrected model

Let \(q\) be portions cooked, before the game, with \(q\) a nonnegative multiple of 10. Profit for demand \(D=d\) is

\[
11\min(q,d)-4q.
\]

Thus the model is

\[
\max_q \quad
\frac{1}{12}\sum_{i=1}^{12}
\left[11\min(q,d_i)-4q\right]
\]

subject to

\[
q=10k,\quad k\in\mathbb Z_{\ge 0}.
\]

Because the largest corrected demand is 405, no \(q>410\) can be optimal: beyond 405, additional portions never sell, while additional cost is incurred.

## Corrected code

```python
demand = [240, 310, 275, 360, 220, 330, 295, 380, 260, 345, 300, 405]

def expected_profit(q):
    return sum(11 * min(q, d) - 4 * q for d in demand) / len(demand)

candidates = range(0, max(demand) + 10, 10)
best_q = max(candidates, key=expected_profit)
best_value = expected_profit(best_q)

print(f"Cook {best_q} portions")
print(f"Expected profit: {best_value:.2f} EUR per game")
```

Output:

```text
Cook 330 portions
Expected profit: 1934.17 EUR per game
```

At \(q=330\), the sum of expected sales is \(3550/12\), so

\[
11\left(\frac{3550}{12}\right)-4(330)
=\frac{23210}{12}
=1934.166\ldots
\]

EUR per game.

```json
{
  "objective_value": 1934.1666666666667,
  "objective_label": "expected profit per game (EUR)",
  "decision": { "portions_to_cook": 330 },
  "sense": "max",
  "model_class": "single-period discrete newsvendor expected-profit maximization using censored-demand reconstruction",
  "assumptions": [
    "On sold-out games, total demand equals portions sold plus the queue count, because each queued customer wanted one portion and nobody else came after the truck sold out.",
    "On non-sold-out games, total demand equals portions sold.",
    "The next game's demand is equally likely to take each of the 12 corrected historical demand values.",
    "The cooking quantity must be a nonnegative multiple of 10 and chosen before the game starts.",
    "Unsold portions have zero salvage value."
  ]
}
```