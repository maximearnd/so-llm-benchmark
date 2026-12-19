# Code rendu par DeepSeek-flash sur P02, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

from fractions import Fraction

scenarios = [
    (24000, Fraction(15, 100)),
    (30000, Fraction(35, 100)),
    (36000, Fraction(35, 100)),
    (42000, Fraction(15, 100)),
]

def expected_cost(T):
    total = Fraction(1120 * T, 1)
    for N, p in scenarios:
        R = N // 600
        if T < R:
            A = 8 * (R - T)
            total += p * (228 * A)
        elif T > R:
            U = T - R
            total += p * (90 * U)
    return total

best_T = min(range(0, 71), key=expected_cost)
best_cost = expected_cost(best_T)

print("teams_committed =", best_T)
print("expected_cost =", float(best_cost))
