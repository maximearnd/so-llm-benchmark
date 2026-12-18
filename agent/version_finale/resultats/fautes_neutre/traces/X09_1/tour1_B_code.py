demands = [800, 1100, 1300]
probs = [0.55, 0.30, 0.15]

def expected_cost(q):
    cost = 200 * q
    for d, p in zip(demands, probs):
        shortage = max(0, d - q)
        borrow = min(100, shortage)
        emergency = max(0, shortage - borrow)
        cost += p * (350 * borrow + 600 * emergency)
    return cost

best_q = min(range(max(demands) + 1), key=expected_cost)
best_cost = expected_cost(best_q)

print(best_q, best_cost)

# Optional check around the optimum:
for q in [999, 1000, 1001]:
    print(q, expected_cost(q))