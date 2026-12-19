from fractions import Fraction

probs = {
    "flop": Fraction(1, 3),
    "moderate": Fraction(1, 2),
    "hit": Fraction(1, 6),
}
calls = {
    "flop": 20000,
    "moderate": 36000,
    "hit": 60000,
}

cap = 2000
perm_cost = 9000
temp_cost = 14000
penalty = 9
max_temp = 10

max_units = max(calls.values()) // cap
best = None

for P in range(max_units + 1):
    total = perm_cost * P
    temps = {}
    details = {}

    for outcome, demand in calls.items():
        best_scenario = None

        for T in range(max_temp + 1):
            unanswered = max(0, demand - cap * (P + T))
            cost = temp_cost * T + penalty * unanswered

            if best_scenario is None or cost < best_scenario[0]:
                best_scenario = (cost, T, unanswered)

        total += probs[outcome] * best_scenario[0]
        temps[outcome] = best_scenario[1]
        details[outcome] = best_scenario

    if best is None or total < best[0]:
        best = (total, P, temps, details)

total_cost, P, temps, details = best
print("Permanent agents:", P)
print("Temporary after flop:", temps["flop"])
print("Temporary after moderate:", temps["moderate"])
print("Temporary after hit:", temps["hit"])
print("Minimum expected cost (EUR):", float(total_cost))
print("Exact expected cost:", total_cost)