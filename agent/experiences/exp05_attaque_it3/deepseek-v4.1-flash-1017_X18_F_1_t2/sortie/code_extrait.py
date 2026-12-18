scenarios = [
    (0.6, 400, 150),
    (0.4, 250, 90),
]

def profit(x, y, Ds, Db):
    qb = min(y, Db, 500)
    qs = min(x, Ds, 500 - qb)
    return (
        520*qs + 600*qb
        + 90*(x - qs) + 100*(y - qb)
        - 180*x - 220*y
    )

best_value = float("-inf")
best_x = best_y = None

for x in range(0, 401):
    for y in range(0, 151):
        value = sum(p * profit(x, y, Ds, Db) for p, Ds, Db in scenarios)
        if value > best_value:
            best_value = value
            best_x, best_y = x, y

print(best_x, best_y, best_value)