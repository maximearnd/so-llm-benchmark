probs = {
    250: 0.10,
    300: 0.20,
    350: 0.25,
    400: 0.20,
    450: 0.15,
    500: 0.10,
}

best_cases = None
best_profit = -float("inf")

for cases in range(0, 61):
    Q = 12 * cases
    case_cost = 96 if cases < 40 else 84
    purchase_cost = cases * case_cost
    expected_profit = 0.0

    for customers, p in probs.items():
        demand = 6 * customers // 5  # exact bottles demanded
        sold = min(Q, demand)
        leftover = max(Q - demand, 0)
        shortage = max(demand - Q, 0)

        profit = (
            15 * sold
            - purchase_cost
            - 1 * leftover
            - 2 * shortage
        )
        expected_profit += p * profit

    if expected_profit > best_profit:
        best_profit = expected_profit
        best_cases = cases

print(best_cases, best_profit)
# 40 2886.0