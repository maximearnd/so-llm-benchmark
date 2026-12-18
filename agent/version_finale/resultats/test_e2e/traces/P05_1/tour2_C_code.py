import numpy as np
from scipy.optimize import linprog

Q = np.array([48.0, 62.0, 75.0])  # thousand L/week
p = np.array([0.25, 0.5, 0.25])
nS = len(Q)

# Variables: xN, xH, xV, xT, f_D, f_O, f_W
c = np.zeros(4 + nS)
c[0], c[1], c[2], c[3] = 180.0, 220.0, 260.0, 340.0
for s in range(nS):
    c[4 + s] = -4.0 * p[s]  # expected transport effect: 18 f_s - 22 f_s = -4 f_s

A_ub, b_ub = [], []
for s, q in enumerate(Q):
    # northern capacity: 0.55 q <= xN
    row = np.zeros(4 + nS); row[0] = -1
    A_ub.append(row); b_ub.append(-0.55 * q)
    # hill capacity: 0.15 q + f_s <= xH
    row = np.zeros(4 + nS); row[1] = -1; row[4 + s] = 1
    A_ub.append(row); b_ub.append(-0.15 * q)
    # valley capacity: 0.30 q - f_s <= xV
    row = np.zeros(4 + nS); row[2] = -1; row[4 + s] = -1
    A_ub.append(row); b_ub.append(-0.30 * q)
    # trunk capacity: 0.45 q <= xT
    row = np.zeros(4 + nS); row[3] = -1
    A_ub.append(row); b_ub.append(-0.45 * q)
    # firm plant limit: q <= 70, i.e. 0 <= 70 - q
    row = np.zeros(4 + nS)
    A_ub.append(row); b_ub.append(70.0 - q)

bounds = [(0, None)] * 4 + [(0, 0.15 * Q[s]) for s in range(nS)]

const_transport = sum(
    p[s] * (12 * 0.55 * Q[s] + 18 * 0.15 * Q[s]
            + 22 * 0.30 * Q[s] + 28 * 0.45 * Q[s])
    for s in range(nS)
)

res = linprog(c, A_ub=np.array(A_ub), b_ub=np.array(b_ub),
              bounds=bounds, method='highs')

if res.success:
    obj = res.fun + const_transport
    print("Optimal expected weekly cost:", obj)
    print("xN, xH, xV, xT =", res.x[:4])
    print("f_D, f_O, f_W =", res.x[4:])
else:
    print("Infeasible:", res.message)
    print("Wet-week production = 75.0 > plant capacity 70.0, and all milk must reach the plant.")