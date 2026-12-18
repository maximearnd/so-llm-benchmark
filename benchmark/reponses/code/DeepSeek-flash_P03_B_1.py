# Code rendu par DeepSeek-flash sur P03, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

demand_probs = {2: 0.25, 4: 0.50, 6: 0.25}

def cost(q, d):
    order_cost = 95 * q
    express_cost = 310 * max(d - q, 0)
    return_credit = 20 * max(q - d, 0)
    return order_cost + express_cost - return_credit

def expected_cost(q):
    return sum(p * cost(q, d) for d, p in demand_probs.items())

candidate_qs = range(0, max(demand_probs) + 1)
best_q = min(candidate_qs, key=expected_cost)
best_cost = expected_cost(best_q)

print(f"Order {best_q} spare arms")
print(f"Expected cost = {best_cost:.2f} EUR")
