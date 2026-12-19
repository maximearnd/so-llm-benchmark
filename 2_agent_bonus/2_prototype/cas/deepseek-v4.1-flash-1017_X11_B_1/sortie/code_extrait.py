probabilities = [
    (300, 0.10),
    (360, 0.20),
    (420, 0.25),
    (480, 0.20),
    (540, 0.15),
    (600, 0.10),
]

def case_cost(q):
    return 84 if q >= 40 else 96

def expected_profit(q):
    S = 12 * q
    cost = case_cost(q) * q
    total = 0.0
    for demand, p in probabilities:
        profit = (
            15 * min(S, demand)
            - cost
            - 1 * max(S - demand, 0)
            - 2 * max(demand - S, 0)
        )
        total += p * profit
    return total

best_q = max(range(0, 101), key=expected_profit)
best_value = expected_profit(best_q)

print(f"Optimal order: {best_q} cases")
print(f"Maximum expected profit: {best_value:.2f} EUR")