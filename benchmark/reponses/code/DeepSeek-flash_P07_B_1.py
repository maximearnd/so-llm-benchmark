# Code rendu par DeepSeek-flash sur P07, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

from math import prod

hospitals = [
    ("A", 60, 110),
    ("B", 40, 85),
    ("C", 95, 160),
    ("D", 30, 70),
]
cost_per_pack = 4.10
N = prod(U - L + 1 for _, L, U in hospitals)

best_key = None
best = None

for qA in range(60, 111):
    for qB in range(40, 86):
        for qC in range(95, 161):
            for qD in range(30, 71):
                qs = (qA, qB, qC, qD)
                ms = []
                for (_, L, U), q in zip(hospitals, qs):
                    m = max(0, min(q - L + 1, U - L + 1))
                    ms.append(m)

                numerator = prod(ms)  # service probability = numerator / N
                if 10 * numerator >= 9 * N:  # equivalent to probability >= 0.9
                    total = sum(qs)
                    # Min total packs; among ties, maximize success probability.
                    key = (total, -numerator)
                    if best_key is None or key < best_key:
                        best_key = key
                        best = (qs, numerator, total)

qs, numerator, total = best
decision = {name: q for (name, _, _), q in zip(hospitals, qs)}
objective = cost_per_pack * total
success_probability = numerator / N

print("Decision:", decision)
print("Total packs:", total)
print("Objective value (EUR/morning):", objective)
print("Success probability:", success_probability)
