from fractions import Fraction

scenarios = [
    ("Mild season",       5,  4, Fraction(50, 100)),
    ("Northern storms",   6,  5, Fraction(22, 100)),
    ("Southern storms",   4,  6, Fraction(12, 100)),
    ("Severe northern",  10,  5, Fraction(6, 100)),
    ("Severe southern",   5, 10, Fraction(6, 100)),
    ("Twin storms",       8,  8, Fraction(4, 100)),
]

service = Fraction(9, 10)
max_n = max(dn for _, dn, _, _ in scenarios)
max_s = max(ds for _, _, ds, _ in scenarios)

best = None

for x in range(max_n + 1):
    cover_n = sum((p for _, dn, _, p in scenarios if x >= dn), Fraction(0))
    if cover_n < service:
        continue

    short_n = sum((p * max(0, dn - x) for _, dn, _, p in scenarios), Fraction(0))
    cost_n = 30000 * x + 45000 * short_n

    for y in range(max_s + 1):
        cover_s = sum((p for _, _, ds, p in scenarios if y >= ds), Fraction(0))
        if cover_s < service:
            continue

        short_s = sum((p * max(0, ds - y) for _, _, ds, p in scenarios), Fraction(0))
        cost_s = 28000 * y + 45000 * short_s
        total = cost_n + cost_s

        if best is None or total < best[0]:
            best = (total, x, y, cover_n, cover_s, short_n, short_s)

total, x, y, cover_n, cover_s, short_n, short_s = best

print("Nordbach generators:", x)
print("Sudrain generators:", y)
print("Nordbach coverage probability:", cover_n)
print("Sudrain coverage probability:", cover_s)
print("Expected total cost EUR:", total)