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