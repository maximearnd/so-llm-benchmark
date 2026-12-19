from fractions import Fraction

demands = [240, 310, 275, 360, 220, 330, 295, 380, 260, 345, 300, 405]

def expected_profit(q):
    total = sum(11 * min(q, d) - 4 * q for d in demands)
    return Fraction(total, len(demands))

candidates = range(0, 1000, 10)
best_q = max(candidates, key=expected_profit)
best_profit = expected_profit(best_q)

print("portions_to_cook =", best_q)
print("expected_profit_EUR =", float(best_profit))
print("exact_expected_profit =", best_profit)