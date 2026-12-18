import itertools

p = {0: 0.85, 1: 0.12, 2: 0.03}
spare_cost = 18000
failure_cost = 450000
years = 5
annual_spare_cost = spare_cost / years

def evaluate(N):
    seqs = list(itertools.product([0,1,2], repeat=years))
    winter_costs = []  # (cost, probability) for a random winter in the cycle
    for seq in seqs:
        prob = 1.0
        for d in seq:
            prob *= p[d]
        inv = N
        for d in seq:
            uncovered = max(d - inv, 0)
            cost = annual_spare_cost * N + failure_cost * uncovered
            winter_costs.append((cost, prob / years))
            inv = max(inv - d, 0)
    exp_cost = sum(c * pr for c, pr in winter_costs)
    winter_costs.sort(reverse=True, key=lambda x: x[0])
    alpha = 0.05
    remaining = alpha
    tail = 0.0
    for c, pr in winter_costs:
        if remaining <= 0:
            break
        take = min(pr, remaining)
        tail += take * c
        remaining -= take
    cvar = tail / alpha
    return exp_cost, cvar

results = [(N, *evaluate(N)) for N in range(0, 11)]
best_expected = min(results, key=lambda x: x[1])
best_worst5 = min(results, key=lambda x: x[2])

print(best_expected)  # (3, 12983.25375, ...)
print(best_worst5)    # (5, ..., 19299.564)