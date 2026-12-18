cost = 32000
budget = 600000
scenarios = [12, 17, 21]

max_q = budget // cost
feasible = []

for q in range(max_q + 1):
    ok = True
    for d in scenarios:
        army = 2 if d > 20 else 0
        if q + army < d:
            ok = False
    if ok:
        feasible.append(q)

if feasible:
    q = min(feasible)
    print("Buy", q, "ventilators")
    print("Minimum cost:", q * cost, "EUR")
else:
    print("No feasible solution")
    print("Budget allows at most", max_q, "ventilators.")
    required = max(d - (2 if d > 20 else 0) for d in scenarios)
    print("At least", required, "ventilators are required to avoid any shortage.")
    print("Required cost would be", required * cost, "EUR.")