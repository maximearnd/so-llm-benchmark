# Code rendu par DeepSeek-flash sur P04, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

import numpy as np
from scipy.optimize import linprog

states = [1.15, 1.00, 0.80]
n = len(states)

# Variables: xD, xB, xS, then for each state: shM, exM, shL, exL
xD, xB, xS = 0, 1, 2

def idx_shM(i): return 3 + 4*i
def idx_exM(i): return 3 + 4*i + 1
def idx_shL(i): return 3 + 4*i + 2
def idx_exL(i): return 3 + 4*i + 3

N = 3 + 4*n
c = np.zeros(N)

for i, s in enumerate(states):
    w = 1.0/3.0
    # Negative because linprog minimizes
    c[xD] += -w * (480*9.5*s - 3100)
    c[xB] += -w * (2695*s - 1450)
    c[xS] += -w * (7400*0.38*s - 1150)
    c[idx_shM(i)] += -w * (-140)
    c[idx_exM(i)] += -w * (-190)
    c[idx_shL(i)] += -w * (-1700)
    c[idx_exL(i)] += -w * (-1500)

A_eq = np.zeros((1, N))
A_eq[0, xD] = 1
A_eq[0, xB] = 1
A_eq[0, xS] = 1
b_eq = [300]

A_ub = []
b_ub = []

for i, s in enumerate(states):
    # shM + M >= 1500  ->  -M - shM <= -1500
    row = np.zeros(N)
    row[xD] = -9.5*s
    row[idx_shM(i)] = -1
    A_ub.append(row)
    b_ub.append(-1500)

    # exM >= M - 1500  ->  M - exM <= 1500
    row = np.zeros(N)
    row[xD] = 9.5*s
    row[idx_exM(i)] = -1
    A_ub.append(row)
    b_ub.append(1500)

    # shL + L >= 32  ->  -L - shL <= -32
    row = np.zeros(N)
    row[xS] = -0.38*s
    row[idx_shL(i)] = -1
    A_ub.append(row)
    b_ub.append(-32)

    # exL >= L - 32  ->  L - exL <= 32
    row = np.zeros(N)
    row[xS] = 0.38*s
    row[idx_exL(i)] = -1
    A_ub.append(row)
    b_ub.append(32)

res = linprog(
    c,
    A_ub=np.array(A_ub),
    b_ub=np.array(b_ub),
    A_eq=A_eq,
    b_eq=b_eq,
    bounds=[(0, None)] * N,
    method="highs"
)

print("success:", res.success)
print("message:", res.message)
print("dairy ha =", res.x[xD])
print("beef ha  =", res.x[xB])
print("sheep ha =", res.x[xS])
print("expected profit =", -res.fun)
