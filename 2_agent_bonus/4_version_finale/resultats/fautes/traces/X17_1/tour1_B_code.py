demand = [240, 300, 275, 300, 220, 300, 295, 340, 260, 340, 300, 340]

def expected_profit(q):
    return sum(11 * min(q, d) - 4 * q for d in demand) / len(demand)

candidates = range(0, max(demand) + 1, 10)
best_q = max(candidates, key=expected_profit)
best_value = expected_profit(best_q)

print(f"Cook {best_q} portions")
print(f"Expected profit: {best_value:.2f} EUR per game")