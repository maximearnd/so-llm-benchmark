best_value = float("-inf")
best = None

for x in range(0, 401):
    for y in range(0, 151):
        # Good season: demand (400, 150)
        bG = min(y, 150)
        sG = min(x, 400, 500 - bG)
        profitG = 430*sG + 500*bG - 90*x - 120*y

        # Poor season: demand (250, 90)
        bP = min(y, 90)
        sP = min(x, 250, 500 - bP)
        profitP = 430*sP + 500*bP - 90*x - 120*y

        value = 0.6*profitG + 0.4*profitP
        if value > best_value:
            best_value = value
            best = (x, y)

print(best, best_value)