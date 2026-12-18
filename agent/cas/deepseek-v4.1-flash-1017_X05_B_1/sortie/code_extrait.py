scenarios = [
    ("Mild season",             5,  4, 0.50),
    ("Northern storms",         6,  5, 0.22),
    ("Southern storms",         4,  6, 0.12),
    ("Severe northern storm",  10,  5, 0.06),
    ("Severe southern storm",   5, 10, 0.06),
    ("Twin storms",             8,  8, 0.04),
]

purchase_N = 30000
purchase_S = 28000
rental_cost = 45000

max_N = max(dn for _, dn, _, _ in scenarios)
max_S = max(ds for _, _, ds, _ in scenarios)

best = None

for x in range(max_N + 1):
    for y in range(max_S + 1):
        covered_prob = sum(p for _, dn, ds, p in scenarios if dn <= x and ds <= y)
        if covered_prob + 1e-12 < 0.90:
            continue

        expected_rented_units = sum(
            p * (max(0, dn - x) + max(0, ds - y))
            for _, dn, ds, p in scenarios
        )

        cost = purchase_N * x + purchase_S * y + rental_cost * expected_rented_units

        if best is None or cost < best[0] - 1e-9:
            best = (cost, x, y, covered_prob, expected_rented_units)

cost, x, y, covered_prob, expected_rented_units = best

print("Nordbach generators:", x)
print("Sudrain generators:", y)
print("Expected total cost EUR:", cost)
print("Covered probability:", covered_prob)
print("Expected rented generator-units:", expected_rented_units)