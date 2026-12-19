# Code rendu par DeepSeek-flash sur P13, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

N = 1000
p = 0.05
q = 1.0 - p
cost_per_analysis = 46.0

def expected_batch_analyses(s):
    if s == 0:
        return 0.0
    if s == 1:
        return 1.0
    return 1.0 + s * (1.0 - q**s)

def expected_total_analyses(k):
    m, r = divmod(N, k)
    return m * expected_batch_analyses(k) + expected_batch_analyses(r)

best_k = min(range(1, N + 1), key=expected_total_analyses)
best_analyses = expected_total_analyses(best_k)

print("samples_per_batch =", best_k)
print("expected_analyses =", best_analyses)
print("expected_cost_eur =", cost_per_analysis * best_analyses)
