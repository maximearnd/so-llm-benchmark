# Code rendu par DeepSeek-flash sur P12, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

x_vals = [8, 14, 19, 23, 28, 33, 41]
probs = [0.10, 0.15, 0.20, 0.20, 0.15, 0.12, 0.08]
capacity = 312
fare = 89
bump_cost = 240

best_N = None
best_profit = -float('inf')

for N in range(312, 400):
    expected_cost = sum(p * max(0, N - x - capacity) for x, p in zip(x_vals, probs)) * bump_cost
    profit = fare * N - expected_cost
    if profit > best_profit:
        best_profit = profit
        best_N = N

print(best_N, best_profit)
