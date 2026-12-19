## 1. Timeline

1. **Before the season:** The shop chooses the fleet size: number of pairs of skis \(x\) and snowboards \(y\) to purchase. At this point, the snow state and hence the demands for skis and snowboards are unknown. Only the distributions of those demands are known.
2. **During the opening weeks of the season:** The snow conditions become apparent and customer demand is revealed. The shop decides how many pairs of skis and snowboards to fit and rent, subject to available inventory, actual demand, and the workshop capacity. The shop can prioritise one type over the other if capacity is scarce.
3. **At the end of the season:** All purchased equipment that was not rented out is sold to the second-hand dealer. This is mechanical rather than a discretionary decision, but its revenue depends on how much was rented.

## 2. Unknowns

I read ski demand and snowboard demand as independent random variables. Each has a good outcome and a poor outcome, equally likely. Therefore there are four equally weighted combinations:

| Scenario | Ski demand | Snowboard demand | Probability |
|---|---:|---:|---:|
| Snowboards poor, skis poor | 250 | 90 | \(1/4\) |
| Snowboards good, skis poor | 250 | 150 | \(1/4\) |
| Snowboards poor, skis good | 400 | 90 | \(1/4\) |
| Snowboards good, skis good | 400 | 150 | \(1/4\) |

The demand data therefore imply a 50% chance of 400 ski pairs versus 250, and independently a 50% chance of 150 snowboards versus 90.

## 3. Decision variables

| Variable | Meaning | Units | Domain | When chosen |
|---|---|---|---:|---|
| \(x\) | Number of pairs of skis purchased | pairs | integer, \(x\ge 0\) | Before the season, before demand is known |
| \(y\) | Number of snowboards purchased | units | integer, \(y\ge 0\) | Before the season, before demand is known |
| \(r^S_\omega\) | Ski pairs fitted and rented in scenario \(\omega\) | pairs | integer, \(r^S_\omega\ge 0\) | During the season after demand is revealed |
| \(r^B_\omega\) | Snowboards fitted and rented in scenario \(\omega\) | units | integer, \(r^B_\omega\ge 0\) | During the season after demand is revealed |

## 4. Requirements

- **Every rented item must be fitted:** firm operational requirement, quoted as “Every rented item must first be fitted to its user in the workshop.”
- **Workshop capacity:** firm cap, quoted as “The workshop can fit at most 500 items over the opening weeks of the season, skis and snowboards together.” It is not a cost that can be expanded.
- **Unfitted customers are lost:** firm no-backorder condition, quoted as “A customer whose equipment cannot be fitted is not served.”
- **Rentals cannot exceed inventory or demand:** firm logical requirement; the shop cannot rent more than it bought or more than customers request.
- **Purchase timing:** firm timing/information restriction, quoted as “Before the season, the shop buys its rental fleet” and the shop “cannot know” the snow at that time.
- **Disposal of unused equipment:** quoted as “Equipment that is not rented out is sold at the end of the season to a second-hand dealer.” This determines salvage revenue.
- **Expected profit:** this is the quantity to be traded off and maximised, not a constraint, quoted as “The shop wants the highest expected profit for the season.”

## 5. Objective

Maximise expected seasonal profit, measured in EUR:

\[
\text{expected rental revenue}
+\text{expected salvage revenue}
-\text{fleet purchase cost}.
\]

The direction is maximisation.

## 6. Model

Let the four scenarios be \(\omega\in\Omega\), with probabilities \(p_\omega=1/4\), and let

\[
(d^S_\omega,d^B_\omega)
\in\{(250,90),(250,150),(400,90),(400,150)\}.
\]

The integer programme is

\[
\max_{x,y,\{r^S_\omega,r^B_\omega\}}
\left[
-180x-220y
+\frac14\sum_{\omega\in\Omega}
\left(
520r^S_\omega+600r^B_\omega
+90(x-r^S_\omega)+100(y-r^B_\omega)
\right)
\right].
\]

Subject to, for every scenario \(\omega\):

\[
r^S_\omega \le x,
\]
\[
r^S_\omega \le d^S_\omega,
\]
\[
r^B_\omega \le y,
\]
\[
r^B_\omega \le d^B_\omega,
\]
\[
r^S_\omega+r^B_\omega\le 500,
\]
\[
x,y,r^S_\omega,r^B_\omega\in\mathbb Z_{\ge 0}.
\]

Equivalently, after identifying the rental contribution relative to salvage value,

\[
\max\left[
-90x-120y
+\frac14\sum_{\omega\in\Omega}
\left(430r^S_\omega+500r^B_\omega\right)
\right],
\]

with the same constraints. A rented snowboard contributes \(600-100=500\) relative to salvage, while a rented ski pair contributes \(520-90=430\). Thus, if workshop capacity is binding in a scenario, snowboards are fitted first.

## 7. Code

```python
scenarios = [(250, 90), (250, 150), (400, 90), (400, 150)]
prob = 0.25
capacity = 500

ski_cost, board_cost = 180, 220
ski_rent, board_rent = 520, 600
ski_salvage, board_salvage = 90, 100

max_ski_demand = 400
max_board_demand = 150

def scenario_rentals(x, y, ski_demand, board_demand):
    # Relative rental contributions imply snowboards first:
    # snowboard: 600 - 100 = 500; skis: 520 - 90 = 430.
    r_board = min(y, board_demand, capacity)
    r_ski = min(x, ski_demand, capacity - r_board)
    return r_ski, r_board

best_value = float("-inf")
best_decision = None

# Buying beyond maximum possible demand cannot be profitable,
# because purchase price exceeds salvage value in both cases.
for x in range(max_ski_demand + 1):
    for y in range(max_board_demand + 1):
        profit = -ski_cost * x - board_cost * y

        for ski_demand, board_demand in scenarios:
            r_ski, r_board = scenario_rentals(
                x, y, ski_demand, board_demand
            )

            scenario_profit = (
                ski_rent * r_ski
                + board_rent * r_board
                + ski_salvage * (x - r_ski)
                + board_salvage * (y - r_board)
            )
            profit += prob * scenario_profit

        if profit > best_value:
            best_value = profit
            best_decision = (x, y)

print(f"Buy {best_decision[0]} pairs of skis and "
      f"{best_decision[1]} snowboards.")
print(f"Expected profit: {best_value:.2f} EUR")
```

The code gives:

```text
Buy 400 pairs of skis and 150 snowboards.
Expected profit: 140375.00 EUR
```

## 8. Answer

The shop should buy **400 pairs of skis and 150 snowboards**.

At these quantities, the scenario rentals are:

| Scenario | Skis rented | Snowboards rented |
|---|---:|---:|
| Ski 250, board 90 | 250 | 90 |
| Ski 250, board 150 | 250 | 150 |
| Ski 400, board 90 | 400 | 90 |
| Ski 400, board 150 | 350 | 150 |

In the last scenario, total demand is 550 but workshop capacity is 500; the shop fits all 150 snowboards and 350 ski pairs because a snowboard has the larger contribution relative to salvage value.

Average rentals are \(312.5\) ski pairs and \(120\) snowboards. Expected profit is

\[
520(312.5)+600(120)+7{,}875+3{,}000-105{,}000
=140{,}375\ \text{EUR}.
\]

```json
{
  "objective_value": 140375,
  "objective_label": "expected seasonal profit in EUR",
  "decision": {
    "skis": 400,
    "snowboards": 150
  },
  "sense": "max",
  "model_class": "two-stage stochastic integer linear programme with scenario-dependent workshop recourse",
  "assumptions": [
    "Ski demand and snowboard demand are independent random variables, each taking its good and poor values with probability 1/2, so the four demand combinations are equally weighted.",
    "The snow state and thus demand are observed before the shop decides which customers to fit during the opening weeks; fitting allocations can differ by scenario.",
    "Purchased quantities and rented quantities must be whole integers.",
    "Rented equipment generates rental revenue but is not also sold for salvage; salvage applies to equipment not rented during the season.",
    "No operating, fitting, or other costs besides the stated fleet purchase costs are included."
  ]
}
```