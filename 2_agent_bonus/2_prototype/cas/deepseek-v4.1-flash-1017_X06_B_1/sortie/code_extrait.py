p = [0.04, 0.07, 0.09, 0.30, 0.35, 0.15]
A = [-900, -500, -100, 250, 400, 650]
B = [  400, -300,  -50,  60,  80,  40]

alpha = 0.1
limit = 1500.0
best = None

for x in range(21):
    for y in range(21):
        ev = sum(p[i] * (A[i]*x + B[i]*y) for i in range(6))
        losses = [-(A[i]*x + B[i]*y) for i in range(6)]

        # Compute CVaR of loss: average of worst alpha fraction of years.
        pairs = sorted(zip(losses, p), key=lambda t: -t[0])
        remaining = alpha
        cvar = 0.0
        for loss, prob in pairs:
            take = min(prob, remaining)
            cvar += loss * take
            remaining -= take
            if remaining <= 1e-12:
                break
        cvar /= alpha

        if cvar <= limit + 1e-9:
            if best is None or ev > best[0]:
                best = (ev, x, y, cvar)

print(best)
# Best: expected profit = 550.0 thousand EUR,
# A = 2, B = 2, CVaR loss = 1420.0 thousand EUR.