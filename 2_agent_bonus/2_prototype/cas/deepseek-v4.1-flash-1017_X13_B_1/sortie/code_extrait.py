cost = 32_000
budget = 600_000
peaks = [12, 17, 21]

def army_supply(n):
    return 2 if n > 20 else 0

max_affordable = budget // cost
best = None

for x in range(max_affordable + 1):
    if all(x + army_supply(n) >= n for n in peaks):
        if best is None or cost * x < best[0]:
            best = (cost * x, x)

if best is None:
    min_required = max(n - army_supply(n) for n in peaks)
    print("No feasible decision within the hard constraints.")
    print("Minimum ventilators required to respect no-shortage:", min_required)
    print("Cost of that purchase:", min_required * cost, "EUR")
    print("Maximum affordable integer purchase:", max_affordable, "ventilators")
    print("Severe-case shortfall with max affordable purchase:",
          21 - (max_affordable + army_supply(21)))
else:
    objective_value, x = best
    print("Buy", x, "ventilators")
    print("Minimum cost:", objective_value, "EUR")