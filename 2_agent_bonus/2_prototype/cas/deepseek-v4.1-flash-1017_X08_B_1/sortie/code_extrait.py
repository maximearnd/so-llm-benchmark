import math

def pmf(k, c):
    p = 0.4 * (0.6 ** c)
    return math.comb(4, k) * (p ** k) * ((1 - p) ** (4 - k))

def expected_cost(c, s):
    charter_expected = sum((k - s) * pmf(k, c) for k in range(s + 1, 5))
    return 20000 * c + 35000 * s + 160000 * charter_expected

best_cost = float("inf")
best_c = None
best_s = None

# c=5 already costs 100,000 in crews alone, above the best found below,
# but enumerating a bit more is harmless.
for c in range(0, 20):
    for s in range(0, 5):
        cost = expected_cost(c, s)
        if cost < best_cost:
            best_cost = cost
            best_c = c
            best_s = s

print("Optimal extra maintenance crews:", best_c)
print("Optimal spare engines:", best_s)
print("Minimum expected winter cost (EUR):", best_cost)