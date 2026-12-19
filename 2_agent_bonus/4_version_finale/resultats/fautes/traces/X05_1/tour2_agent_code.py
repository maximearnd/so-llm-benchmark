from fractions import Fraction

scenarios = [
    ("Mild season",       5,  4, Fraction(50, 100)),
    ("Northern storms",   6,  5, Fraction(22, 100)),
    ("Southern storms",   4,  6, Fraction(12, 100)),
    ("Severe northern",  10,  5, Fraction(6, 100)),
    ("Severe southern",   5, 10, Fraction(6, 100)),
    ("Twin storms",       8,  8, Fraction(4, 100)),
]

required_coverage = Fraction(9, 10)
max_n = max(dn for _, dn, _, _ in scenarios)
max_s = max(ds for _, _, ds, _ in scenarios)

best = None

for x_n in range(max_n + 1):
    for x_s in range(max_s + 1):
        # Joint coverage: both districts must be covered in the same scenario.
        joint_coverage = sum(
            (p for _, dn, ds, p in scenarios if x_n >= dn and x_s >= ds),
            Fraction(0)
        )

        if joint_coverage < required_coverage:
            continue

        expected_shortage_n = sum(
            (p * max(0, dn - x_n) for _, dn, _, p in scenarios),
            Fraction(0)
        )
        expected_shortage_s = sum(
            (p * max(0, ds - x_s) for _, _, ds, p in scenarios),
            Fraction(0)
        )

        total_cost = (
            30000 * x_n
            + 28000 * x_s
            + 45000 * (expected_shortage_n + expected_shortage_s)
        )

        if best is None or total_cost < best[0]:
            best = (
                total_cost,
                x_n,
                x_s,
                joint_coverage,
                expected_shortage_n,
                expected_shortage_s,
            )

total_cost, x_n, x_s, joint_coverage, short_n, short_s = best

print("Nordbach generators:", x_n)
print("Sudrain generators:", x_s)
print("Joint coverage probability:", joint_coverage)
print("Expected Nordbach shortage:", short_n)
print("Expected Sudrain shortage:", short_s)
print("Expected total cost EUR:", total_cost)