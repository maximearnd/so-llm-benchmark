scenarios = [
    (400, 150),
    (400, 90),
    (250, 150),
    (250, 90),
]
p = 0.25
CAP = 500

def scenario_profit(x, y, ds, db):
    # Boards have higher net rental margin over salvage than skis:
    # boards: 600 - 100 = 500; skis: 520 - 90 = 430.
    rb = min(y, db)
    remaining_capacity = max(0, CAP - rb)
    rs = min(x, ds, remaining_capacity)

    revenue_rented = 520 * rs + 600 * rb
    salvage = 90 * (x - rs) + 100 * (y - rb)
    purchase_cost = 180 * x + 220 * y
    return revenue_rented + salvage - purchase_cost

def expected_profit(x, y):
    return sum(p * scenario_profit(x, y, ds, db)
               for ds, db in scenarios)

best_val = None
best_x = None
best_y = None

for x in range(0, 401):   # no need to buy more than max ski demand
    for y in range(0, 151):  # no need to buy more than max snowboard demand
        val = expected_profit(x, y)
        if best_val is None or val > best_val:
            best_val = val
            best_x = x
            best_y = y

print("skis =", best_x)
print("snowboards =", best_y)
print("expected profit =", best_val)