import numpy as np
from scipy.optimize import linprog

scenarios = [("D","D",0.36), ("D","W",0.11),
             ("W","D",0.09), ("W","W",0.44)]

# Variables: x, yD, yW, q_DD, q_DW, q_WD, q_WW, a_DD, a_DW, a_WD, a_WW
n = 11
c_profit = np.zeros(n)

# Profit coefficients before subtracting
c_profit[0] = -380.0          # sowing cost per ha
c_profit[1] = -0.47 * 100.0    # expected irrigation cost if dry forecast
c_profit[2] = -0.53 * 100.0    # expected irrigation cost if wet forecast

for i, (_, _, p) in enumerate(scenarios):
    c_profit[3 + i] = 30.0 * p
    c_profit[7 + i] = 30.0 * p

# linprog minimizes, so minimize negative profit
c = -c_profit

A_ub = []
b_ub = []

# yD <= x
row = np.zeros(n); row[0] = -1; row[1] = 1
A_ub.append(row); b_ub.append(0)

# yW <= x
row = np.zeros(n); row[0] = -1; row[2] = 1
A_ub.append(row); b_ub.append(0)

# a_i <= q_i
for i in range(4):
    row = np.zeros(n); row[3 + i] = -1; row[7 + i] = 1
    A_ub.append(row); b_ub.append(0)

A_eq = []
b_eq = []

# q_DD = 5x + 3yD
row = np.zeros(n); row[0] = -5; row[1] = -3; row[3] = 1
A_eq.append(row); b_eq.append(0)

# q_DW = 9x
row = np.zeros(n); row[0] = -9; row[4] = 1
A_eq.append(row); b_eq.append(0)

# q_WD = 5x + 3yW
row = np.zeros(n); row[0] = -5; row[2] = -3; row[5] = 1
A_eq.append(row); b_eq.append(0)

# q_WW = 9x
row = np.zeros(n); row[0] = -9; row[6] = 1
A_eq.append(row); b_eq.append(0)

bounds = [(0, 150), (0, None), (0, None)] + [(0, None)] * 4 + [(0, 700)] * 4

res = linprog(
    c,
    A_ub=np.array(A_ub),
    b_ub=np.array(b_ub),
    A_eq=np.array(A_eq),
    b_eq=np.array(b_eq),
    bounds=bounds,
    method="highs"
)

x, yD, yW = res.x[:3]
expected_profit = -res.fun

print("Hectares sown:", x)
print("Hectares irrigated if forecast is dry:", yD)
print("Hectares irrigated if forecast is wet:", yW)
print("Maximum expected profit (EUR):", expected_profit)