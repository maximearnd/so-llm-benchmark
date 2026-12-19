D = [240, 300, 275, 300, 220, 300, 295, 340, 260, 340, 300, 340]
n = len(D)

def expected_profit(q):
    return sum(11 * min(q, d) - 4 * q for d in D) / n

best_q = None
best_value = float("-inf")

for q in range(0, max(D) + 1, 10):
    value = expected_profit(q)
    if value > best_value:
        best_value = value
        best_q = q

print(f"Portions to cook: {best_q}")
print(f"Maximum expected profit per game: {best_value:.2f} EUR")