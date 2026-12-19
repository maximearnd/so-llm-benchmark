scenarios = [
    ("Mild season",             5,  4, 0.50),
    ("Northern storms",         6,  5, 0.22),
    ("Southern storms",         4,  6, 0.12),
    ("Severe northern storm",  10,  5, 0.06),
    ("Severe southern storm",   5, 10, 0.06),
    ("Twin storms",             8,  8, 0.04),
]

cost_N = 30000
cost_S = 28000
rental_cost = 45000
alpha = 0.90

max_N = max(dn for _, dn, _, _ in scenarios)
max_S = max(ds for _, _, ds, _ in scenarios)

best = None

for N in range(max_N + 1):
    cover_N = sum(p for _, dn, _, p in scenarios if N >= dn)
    if cover_N + 1e-12 < alpha:
        continue

    for S in range(max_S + 1):
        cover_S = sum(p for _, _, ds, p in scenarios if S >= ds)
        if cover_S + 1e-12 < alpha:
            continue

        expected_rental = 0.0
        for _, dn, ds, p in scenarios:
            missing_N = max(dn - N, 0)
            missing_S = max(ds - S, 0)
            expected_rental += p * rental_cost * (missing_N + missing_S)

        total_cost = cost_N * N + cost_S * S + expected_rental

        if best is None or total_cost < best["total_cost"] - 1e-9:
            best = {
                "total_cost": total_cost,
                "N": N,
                "S": S,
                "cover_N": cover_N,
                "cover_S": cover_S,
                "expected_rental": expected_rental,
            }

print("Optimal Nordbach generators:", best["N"])
print("Optimal Sudrain generators:  ", best["S"])
print("Expected total cost EUR:     ", best["total_cost"])
print("Expected rental cost EUR:    ", best["expected_rental"])
print("Nordbach coverage probability:", best["cover_N"])
print("Sudrain coverage probability: ", best["cover_S"])