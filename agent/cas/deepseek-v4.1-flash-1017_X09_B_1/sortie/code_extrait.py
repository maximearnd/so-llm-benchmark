demands = [
    (800, 0.55, True),    # normal; emergency available
    (1100, 0.30, True),   # flu; emergency available
    (1300, 0.15, False),  # severe flu + strike; no emergency distributor
]

c_order = 200
c_borrow = 350
c_emergency = 600
borrow_cap = 100

def expected_cost(Q):
    total = c_order * Q
    for d, p, emergency_available in demands:
        shortage = max(0, d - Q)
        borrowed = min(shortage, borrow_cap)
        remaining = shortage - borrowed

        if remaining > 0 and not emergency_available:
            return None  # infeasible: patients would go without drug

        emergency = remaining if emergency_available else 0
        total += p * (c_borrow * borrowed + c_emergency * emergency)
    return total

max_Q = max(d for d, _, _ in demands)
best = None

for Q in range(max_Q + 1):
    cost = expected_cost(Q)
    if cost is not None and (best is None or cost < best[1]):
        best = (Q, cost)

print("order_boxes =", best[0])
print("expected_cost_EUR =", best[1])