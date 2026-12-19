demand = [240, 310, 275, 360, 220, 330, 295, 380, 260, 345, 300, 405]

def expected_profit(q):
    return sum(11 * min(q, d) - 4 * q for d in demand) / len(demand)

candidates = range(0, max(demand) + 10, 10)
best_q = max(candidates, key=expected_profit)
best_value = expected_profit(best_q)

print(f"Cook {best_q} portions")
print(f"Expected profit: {best_value:.2f} EUR per game")