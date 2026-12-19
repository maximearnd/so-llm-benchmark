scenarios = [
    ("Mild season",             5,  4, 0.50),
    ("Northern storms",         6,  5, 0.22),
    ("Southern storms",         4,  6, 0.12),
    ("Severe northern storm",  10,  5, 0.06),
    ("Severe southern storm",   5, 10, 0.06),
    ("Twin storms",             8,  8, 0.04),
]

max_N = max(n for _, n, _, _ in scenarios)
max_S = max(s for _, _, s, _ in scenarios)

best = (float("inf"), None)

for xN in range(max_N + 1):
    for xS in range(max_S + 1):
        coverN = sum(p for _, n, _, p in scenarios if n <= xN)
        coverS = sum(p for _, _, s, p in scenarios if s <= xS)

        if coverN >= 0.90 and coverS >= 0.90:
            expected_rental_units = sum(
                p * (max(n - xN, 0) + max(s - xS, 0))
                for _, n, s, p in scenarios
            )
            total_cost = 30000 * xN + 28000 * xS + 45000 * expected_rental_units

            if total_cost < best[0]:
                best = (total_cost, (xN, xS))

print("Best decision:", best[1])
print("Minimum expected total cost:", best[0])