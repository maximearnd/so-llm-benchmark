scenarios = [
    (5, 4, 0.50),   # Mild
    (6, 5, 0.22),   # Northern storms
    (4, 6, 0.12),   # Southern storms
    (10, 5, 0.06),  # Severe northern
    (5, 10, 0.06),  # Severe southern
    (8, 8, 0.04),   # Twin storms
]

cost_N = 30000
cost_S = 28000
rental_cost = 45000
alpha = 0.90

max_N = max(dn for dn, ds, p in scenarios)
max_S = max(ds for dn, ds, p in scenarios)

best = None

for N in range(max_N + 1):
    for S in range(max_S + 1):
        coverage = sum(
            p for dn, ds, p in scenarios
            if N >= dn and S >= ds
        )

        if coverage + 1e-12 < alpha:
            continue

        expected_rental = 0.0
        for dn, ds, p in scenarios:
            missing_N = max(dn - N, 0)
            missing_S = max(ds - S, 0)
            expected_rental += p * rental_cost * (missing_N + missing_S)

        total_cost = cost_N * N + cost_S * S + expected_rental

        if best is None or total_cost < best["total_cost"] - 1e-9:
            best = {
                "N": N,
                "S": S,
                "coverage": coverage,
                "expected_rental": expected_rental,
                "total_cost": total_cost,
            }

print(best)