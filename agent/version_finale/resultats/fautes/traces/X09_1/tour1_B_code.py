ds = [800, 1100, 1300]
ps = [0.55, 0.30, 0.15]
c_order = 200
c_borrow = 350
c_emergency = 600
borrow_cap = 100

best_Q = None
best_cost = float("inf")

for Q in range(0, max(ds) + 1):
    expected_cost = c_order * Q

    for d, p in zip(ds, ps):
        shortage = max(0, d - Q)
        borrow = min(shortage, borrow_cap)
        emergency = max(0, shortage - borrow_cap)
        expected_cost += p * (c_borrow * borrow + c_emergency * emergency)

    if expected_cost < best_cost - 1e-9:
        best_cost = expected_cost
        best_Q = Q

print("Q* (boxes) =", best_Q)
print("Expected quarterly cost (EUR) =", best_cost)