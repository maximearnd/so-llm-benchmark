cost_s, cost_b = 180, 220
rev_s, rev_b = 520, 600
sal_s, sal_b = 90, 100
capacity = 500

# Equally likely independent good/poor demand states
scenarios = [
    (400, 150),  # ski good, snowboard good
    (400, 90),   # ski good, snowboard poor
    (250, 150),  # ski poor, snowboard good
    (250, 90),   # ski poor, snowboard poor
]
prob = 0.25

def scenario_profit(x, y, Ds, Db):
    # Fit snowboards first: higher net margin over salvage
    qb = min(y, Db, capacity)
    qs = min(x, Ds, capacity - qb)
    return (
        rev_s * qs + rev_b * qb
        + sal_s * (x - qs) + sal_b * (y - qb)
        - cost_s * x - cost_b * y
    )

def expected_profit(x, y):
    return sum(prob * scenario_profit(x, y, Ds, Db)
               for Ds, Db in scenarios)

best_x = best_y = None
best_value = float("-inf")

for x in range(0, 401):
    for y in range(0, 151):
        value = expected_profit(x, y)
        if value > best_value:
            best_value = value
            best_x, best_y = x, y

print(best_x, best_y, best_value)