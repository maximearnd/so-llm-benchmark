## 1. Timeline

1. **Before March:** The organisers know the demand distribution, the ticket margin, the module and standing-place costs, and the capacities. They do **not** know actual demand.
2. **March:** The organisers choose the number of grandstand modules, \(x\). This decision is made using only the demand distribution and the other known parameters. Modules cannot be added later.
3. **May:** The actual demand \(D\) becomes known exactly when ticket sales open. The organisers now know both \(D\) and the previously chosen \(x\).
4. **After demand is known in May:** The organisers choose how many standing places \(y\) to provide/use, up to 600. This choice is made with knowledge of \(D\) and the grandstand capacity \(500x\).
5. **Sales:** Tickets are sold up to demand and available capacity. Anyone beyond \(500x+y\) is turned away.

## 2. Unknowns

The only uncertain quantity is total demand \(D\):

\[
D=
\begin{cases}
1800, & \text{probability }0.3,\\
3100, & \text{probability }0.5,\\
4600, & \text{probability }0.2.
\end{cases}
\]

By May, \(D\) is observed exactly, so there is no remaining uncertainty when the standing-place decision is taken.

## 3. Decision variables

- \(x\): number of 500-seat grandstand modules booked. Units: modules. Domain: nonnegative integer. Chosen in **March**, before demand is known.
- \(y_\omega\): standing-area places used in demand scenario \(\omega\). Units: places. Domain: integer \(0\le y_\omega\le 600\). Chosen in **May**, after \(D_\omega\) is known.
- \(t_\omega\): tickets sold in scenario \(\omega\). Units: tickets. Domain: integer, \(0\le t_\omega\le D_\omega\). It is effectively determined in May once capacity and standing places are selected.

## 4. Requirements

- **Booking timing:** “Modules must be booked in March.” This is a firm requirement.
- **Block size:** Modules “come in blocks of 500 seats.” This is a firm indivisibility requirement, so \(x\) must be an integer and capacity is \(500x\).
- **Module cost:** “18,000 EUR per module for the weekend.” This is a cost to be traded off against revenue, not a constraint.
- **Standing-area limit:** The organisers can rent standing capacity “for up to 600 extra spectators.” The upper bound of 600 is firm; how much of it to use is optional and traded off against cost.
- **Standing-area cost:** “at 30 EUR per standing place used.” This is a cost traded off against the 65 EUR ticket margin.
- **Turn-away limit:** “People beyond that are turned away.” This is a firm capacity restriction: no more than \(500x+600\) can be admitted.
- **Ticket margin:** “Each ticket sold leaves a margin of 65 EUR.” This is a revenue parameter, not a constraint.
- **Demand knowledge:** “by then the organisers know exactly how many people want to come.” This fixes the information available before the standing-area decision.

## 5. Objective

The objective is to **maximise expected profit** over the three demand scenarios. Profit in a scenario is ticket margin minus module cost and standing-place cost:

\[
\text{Profit}=65t-18{,}000x-30y.
\]

The text says the organisers “want the highest expected profit,” so the direction is maximisation and the criterion is risk-neutral expected profit.

## 6. Mathematical model

Let scenarios be indexed by \(\omega\in\{1,2,3\}\), with

\[
(D_1,D_2,D_3)=(1800,3100,4600),\qquad
(p_1,p_2,p_3)=(0.3,0.5,0.2).
\]

The two-stage stochastic integer program is

\[
\max_{x,\{t_\omega,y_\omega\}}
\quad
\sum_{\omega=1}^{3}p_\omega
\left(65t_\omega-30y_\omega\right)-18{,}000x
\]

subject to

\[
\begin{aligned}
x &\in \mathbb Z_{\ge 0},\\
t_\omega &\in \mathbb Z_{\ge 0},
&& \omega=1,2,3,\\
y_\omega &\in \mathbb Z_{\ge 0},
&& \omega=1,2,3,\\
t_\omega &\le D_\omega,
&& \omega=1,2,3,\\
y_\omega &\le 600,
&& \omega=1,2,3,\\
t_\omega &\le 500x+y_\omega,
&& \omega=1,2,3.
\end{aligned}
\]

Because the standing-place cost is positive and capacity is scarce, the optimum uses standing places only when demand exceeds \(500x\). Equivalently, for fixed \(x\) and demand \(D_\omega\),

\[
y_\omega=\min\!\left(600,\max(0,D_\omega-500x)\right),
\]

and

\[
t_\omega=\min(D_\omega,500x+y_\omega).
\]

For fixed \(x\), scenario profit is therefore

\[
\pi_\omega(x)
=65\min(D_\omega,500x+600)
-18{,}000x
-30\min\!\left(600,\max(0,D_\omega-500x)\right),
\]

taking care that the first expression applies together with the actual standing count above; equivalently the recursion via \(y_\omega\) and \(t_\omega\) is unambiguous.

## 7. Code

```python
demands = [1800, 3100, 4600]
probabilities = [0.3, 0.5, 0.2]

def scenario_profit(x, demand):
    grandstand_capacity = 500 * x
    standing_used = min(600, max(0, demand - grandstand_capacity))
    tickets_sold = min(demand, grandstand_capacity + standing_used)

    profit = (
        65 * tickets_sold
        - 18_000 * x
        - 30 * standing_used
    )
    return profit, tickets_sold, standing_used

def expected_profit(x):
    return sum(
        p * scenario_profit(x, d)[0]
        for d, p in zip(demands, probabilities)
    )

# There is no benefit in considering modules beyond the largest demand
# plus a small margin; the optimum is far below this bound.
module_range = range(0, 20)

expected_profits = {
    x: expected_profit(x) for x in module_range
}

best_x = max(expected_profits, key=expected_profits.get)
best_expected_profit = expected_profits[best_x]

# Value with a perfect forecast before the March booking
perfect_forecast_value_before_payment = 0.0
perfect_choices = {}

for d, p in zip(demands, probabilities):
    best_for_d = max(
        ((scenario_profit(x, d)[0], x) for x in module_range),
        key=lambda pair: pair[0]
    )
    best_profit_for_d, best_x_for_d = best_for_d
    perfect_choices[d] = (best_x_for_d, best_profit_for_d)
    perfect_forecast_value_before_payment += p * best_profit_for_d

evpi = (
    perfect_forecast_value_before_payment
    - best_expected_profit
)

print("Optimal number of grandstand modules:", best_x)
print("Maximum expected profit (EUR):", round(best_expected_profit, 2))
print("Demand-contingent choices with perfect forecast:",
      perfect_choices)
print("Expected profit with perfect forecast before payment (EUR):",
      round(perfect_forecast_value_before_payment, 2))
print("Maximum payment for a perfect forecast / EVPI (EUR):",
      round(evpi, 2))
```

## 8. Answer

The expected profits for the relevant module choices are:

| Modules \(x\) | Grandstand seats | Expected profit (EUR) |
|---:|---:|---:|
| 0 | 0 | 21,000 |
| 1 | 500 | 35,500 |
| 2 | 1,000 | 50,000 |
| 3 | 1,500 | 61,350 |
| 4 | 2,000 | 68,800 |
| **5** | **2,500** | **73,550** |
| 6 | 3,000 | 69,550 |
| 7 | 3,500 | 59,550 |
| 8 | 4,000 | 48,050 |
| 9 | 4,500 | 33,050 |
| 10 | 5,000 | 15,650 |

Thus the best March decision is to book **5 modules**, giving 2,500 grandstand seats and maximum expected profit **73,550 EUR**.

With 5 modules:

- Demand 1,800: use no standing places; profit \(65(1800)-5(18{,}000)=27{,}000\).
- Demand 3,100: use 600 standing places; profit \(65(3100)-30(600)-5(18{,}000)=93{,}500\).
- Demand 4,600: still admit 3,100 and use 600 standing places; profit is also \(93{,}500\).

With a perfect forecast before March, the best choices would be:

- Demand 1,800: book 3 modules and use 300 standing places; profit \(54{,}000\).
- Demand 3,100: book 5 modules and use 600 standing places; profit \(93{,}500\).
- Demand 4,600: book 8 modules and use 600 standing places; profit \(137{,}000\).

Expected profit with perfect information is therefore

\[
0.3(54{,}000)+0.5(93{,}500)+0.2(137{,}000)
=90{,}350\text{ EUR}.
\]

The expected value of perfect information is

\[
90{,}350-73{,}550=16{,}800\text{ EUR}.
\]

So a perfect forecast is worth at most **16,800 EUR**.

```json
{
  "objective_value": 16800,
  "objective_label": "Maximum expected payment worth making for a perfect demand forecast before March booking (EVPI), EUR",
  "decision": {
    "grandstand_modules": 5,
    "perfect_forecast_max_payment_EUR": 16800
  },
  "sense": "max",
  "model_class": "Two-stage stochastic integer program with recourse for capacity booking and standing overflow",
  "assumptions": [
    "Standing-area capacity can be arranged after May demand is known, and only standing places actually used incur the 30 EUR charge.",
    "Each admitted spectator generates a 65 EUR ticket margin before any standing-place cost; standing places instead of grandstand seats incur the additional 30 EUR cost.",
    "Grandstand modules are paid for in March and cannot be refunded, even if some seats remain unsold.",
    "Demand is known exactly before the standing-area and ticket-sales decisions are made.",
    "The objective is risk-neutral expected profit maximisation."
  ]
}
```