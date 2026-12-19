import numpy as np
from scipy.optimize import minimize

def revenue(q):
    if q <= 700:
        return 60.0 * q
    return 42000.0 + 30.0 * (q - 700.0)

p_FD = 0.47
p_FW = 0.53

p_WD = 11/47
p_DD = 36/47
p_WW = 44/53
p_DW = 9/53

def expected_profit(x):
    H, ID, IW = x

    # enforce bounds and irrigation <= sown area
    if H < -1e-9 or H > 150 + 1e-9:
        return -1e100
    if ID < -1e-9 or ID > H + 1e-9:
        return -1e100
    if IW < -1e-9 or IW > H + 1e-9:
        return -1e100

    profit_dry_forecast = (
        -380.0 * H
        -100.0 * ID
        + p_WD * revenue(9.0 * H)
        + p_DD * revenue(5.0 * H + 3.0 * ID)
    )

    profit_wet_forecast = (
        -380.0 * H
        -100.0 * IW
        + p_WW * revenue(9.0 * H)
        + p_DW * revenue(5.0 * H + 3.0 * IW)
    )

    return p_FD * profit_dry_forecast + p_FW * profit_wet_forecast

def neg_profit(x):
    return -expected_profit(x)

bounds = [(0.0, 150.0), (0.0, 150.0), (0.0, 150.0)]

constraints = [
    {"type": "ineq", "fun": lambda x: x[0] - x[1]},  # H >= ID
    {"type": "ineq", "fun": lambda x: x[0] - x[2]},  # H >= IW
]

starts = [
    (70.0, 70.0, 0.0),
    (700/9, 700/9, 0.0),
    (100.0, 50.0, 0.0),
    (150.0, 0.0, 0.0),
]

best = None
for s in starts:
    res = minimize(
        neg_profit,
        s,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    if res.success and (best is None or res.fun < best.fun):
        best = res

H, ID, IW = best.x
print("Hectares sown:", H)
print("Hectares irrigated if forecast dry:", ID)
print("Hectares irrigated if forecast wet:", IW)
print("Maximum expected profit:", -best.fun)