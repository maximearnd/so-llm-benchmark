scenarios = [
    ("Mild season",             5,  4, 0.50),
    ("Northern storms",         6,  5, 0.22),
    ("Southern storms",         4,  6, 0.12),
    ("Severe northern storm",  10,  5, 0.06),
    ("Severe southern storm",   5, 10, 0.06),
    ("Twin storms",             8,  8, 0.04),
]

max_n = max(n for _, n, _, _ in scenarios)
max_s = max(s for _, _, s, _ in scenarios)

best_cost = float("inf")
best_decision = None
best_rental_units = None
best_service = None

# Buying more than the maximum possible need is never useful.
for x_n in range(max_n + 1):
    for x_s in range(max_s + 1):
        service = sum(
            p for _, n, s, p in scenarios
            if n <= x_n and s <= x_s
        )
        if service + 1e-12 < 0.90:
            continue

        expected_rental_units = sum(
            p * (max(n - x_n, 0) + max(s - x_s, 0))
            for _, n, s, p in scenarios
        )

        cost = (
            30000 * x_n
            + 28000 * x_s
            + 45000 * expected_rental_units
        )

        if cost < best_cost - 1e-9:
            best_cost = cost
            best_decision = (x_n, x_s)
            best_rental_units = expected_rental_units
            best_service = service

print("Nordbach generators:", best_decision[0])
print("Sudrain generators:", best_decision[1])
print("Service probability:", best_service)
print("Expected rented units:", best_rental_units)
print("Minimum expected total cost (EUR):", round(best_cost, 2))