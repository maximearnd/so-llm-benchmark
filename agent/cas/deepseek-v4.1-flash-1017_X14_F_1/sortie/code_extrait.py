from scipy.optimize import minimize

def revenue(q):
    if q <= 700:
        return 60.0 * q
    return 42000.0 + 30.0 * (q - 700.0)

P_FD = 0.47
P_FW = 0.53

pWD = 11/47   # actual wet given forecast dry
pDD = 36/47   # actual dry given forecast dry
pWW = 44/53   # actual wet given forecast wet
pDW = 9/53    # actual dry given forecast wet

def neg_profit(x):
    Hd, Id, Hw, Iw = x

    profit_d = (
        -380*Hd - 100*Id
        + pWD * revenue(9*Hd)
        + pDD * revenue(5*Hd + 3*Id)
    )

    profit_w = (
        -380*Hw - 100*Iw
        + pWW * revenue(9*Hw)
        + pDW * revenue(5*Hw + 3*Iw)
    )

    return -(P_FD * profit_d + P_FW * profit_w)

bounds = [(0, 150), (0, 150), (0, 150), (0, 150)]
constraints = [
    {"type": "ineq", "fun": lambda x: x[0] - x[1]},  # Hd >= Id
    {"type": "ineq", "fun": lambda x: x[2] - x[3]},  # Hw >= Iw
]

starts = [
    (70, 70, 70, 0),
    (78, 78, 78, 0),
    (100, 50, 80, 0),
    (150, 0, 150, 0),
]

best = None
for s in starts:
    res = minimize(
        neg_profit, s, method="SLSQP",
        bounds=bounds, constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 1000}
    )
    if res.success and (best is None or res.fun < best.fun):
        best = res

Hd, Id, Hw, Iw = best.x
print("Hectares sown if forecast dry:", Hd)
print("Hectares irrigated if forecast dry:", Id)
print("Hectares sown if forecast wet:", Hw)
print("Hectares irrigated if forecast wet:", Iw)
print("Maximum expected profit:", -best.fun)