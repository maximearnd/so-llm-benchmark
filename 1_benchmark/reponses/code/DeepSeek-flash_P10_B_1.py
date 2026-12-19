# Code rendu par DeepSeek-flash sur P10, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

import numpy as np
from scipy.optimize import linprog

L = np.array([70., 50., 120.])
c = np.array([3100., 1900., 1400.])
e = np.array([64000., 38000., 21000.])
r = 11000.
p = np.array([0.45, 0.30, 0.20, 0.05])
F = np.array([[3., 2., 6.],
              [5., 4., 9.],
              [9., 6., 14.],
              [16., 11., 23.]])

A = F @ e
b = c[None, :] - ((e - r)[None, :] / L[None, :]) * F

mean_A = p @ A
mean_b = p @ b
r0 = A - mean_A
rcoef = b - mean_b[None, :]

# variables: [x_C, x_I, x_O, q_mild, q_normal, q_cold, q_severe]
obj = np.concatenate([mean_b, 3.0 * p])

budget_row = np.concatenate([c, np.zeros(4)])
risk_rows = np.hstack([rcoef, -np.eye(4)])
A_ub = np.vstack([budget_row, risk_rows])
b_ub = np.concatenate([[420000.], -r0])

bounds = [(0, L[0]), (0, L[1]), (0, L[2])] + [(0, None)] * 4

res = linprog(obj, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
objective = mean_A + res.fun

print(res.success, res.message)
print("x_C, x_I, x_O =", res.x[:3])
print("q =", res.x[3:])
print("mean cost =", mean_A + mean_b @ res.x[:3])
print("objective =", objective)
