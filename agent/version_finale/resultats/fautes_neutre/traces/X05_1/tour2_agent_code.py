from fractions import Fraction

scenarios = [
    ("Mild season",           5,  4, Fraction("0.50")),
    ("Northern storms",       6,  5, Fraction("0.22")),
    ("Southern storms",       4,  6, Fraction("0.12")),
    ("Severe northern storm",10,  5, Fraction("0.06")),
    ("Severe southern storm", 5, 10, Fraction("0.06")),
    ("Twin storms",           8,  8, Fraction("0.04")),
]

max_N = max(n for _, n, _, _ in scenarios)
max_S = max(s for _, _, s, _ in scenarios)
required = Fraction(9, 10)

best_cost = None
best_decision = None

# Buying above maximum possible demand can never be optimal.
for x_N in range(max_N + 1):
    for x_S in range(max_S + 1):
        cover_N = sum(p for _, n, _, p in scenarios if n <= x_N)
        cover_S = sum(p for _, _, s, p in scenarios if s <= x_S)

        if cover_N >= required and cover_S >= required:
            expected_shortage_units = sum(
                p * (max(n - x_N, 0) + max(s - x_S, 0))
                for _, n, s, p in scenarios
            )

            cost = (
                Fraction(30000 * x_N + 28000 * x_S)
                + Fraction(45000) * expected_shortage_units
            )

            if best_cost is None or cost < best_cost:
                best_cost = cost
                best_decision = (x_N, x_S)

print("Generators for Nordbach:", best_decision[0])
print("Generators for Sudrain:", best_decision[1])
print("Minimum expected total cost (EUR):", float(best_cost))