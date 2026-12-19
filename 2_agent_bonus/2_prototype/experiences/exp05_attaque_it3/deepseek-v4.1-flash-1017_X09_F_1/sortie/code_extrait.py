states = [
    ("normal", 800, 0.55),
    ("flu", 1100, 0.30),
    ("severe", 1300, 0.15),
]
BORROW_LIMIT = 100

def expected_cost(Q):
    total = 200 * Q
    for name, demand, prob in states:
        shortage = max(demand - Q, 0)
        borrowed = min(shortage, BORROW_LIMIT)
        emergency = max(shortage - BORROW_LIMIT, 0)
        total += prob * (350 * borrowed + 600 * emergency)
    return total

best_cost, best_Q = min((expected_cost(Q), Q) for Q in range(0, 2001))
print(f"Optimal order quantity: {best_Q} boxes")
print(f"Minimum expected quarterly cost: EUR {best_cost:.2f}")