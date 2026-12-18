# Code rendu par DeepSeek-flash sur P05, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

import numpy as np
from scipy.optimize import linprog

# Thousand litres per week
T = np.array([48.0, 62.0, 75.0])
p = np.array([0.25, 0.5, 0.25])

# Farm-group quantities by scenario, thousand litres/week
N = 0.55 * T          # Bruyeres + Combelle + Darnac
E = 0.15 * T          # Eyzac
F = 0.15 * T          # Fontbelle
G = 0.15 * T          # Gazeau
Z = 0.45 * T          # All southern milk on trunk run

# Variables:
# [xN, xH, xV, xT, fH_dry, fH_ord, fH_wet]
# fH_s is Fontbelle sent by hill in scenario s.
c = np.zeros(7)
c[:4] = [180.0, 220.0, 260.0, 340.0]
for s in range(3):
    # Moving one unit of Fontbelle by hill instead of valley changes
    # variable cost from 22 to 18.
    c[4 + s] = p[s] * (18.0 - 22.0)

A = []
b = []

for s in range(3):
    # n_s <= xN
    row = np.zeros(7); row[0] = -1.0
    A.append(row); b.append(-N[s])

    # E_s + fH_s <= xH
    row = np.zeros(7); row[1] = -1.0; row[4 + s] = 1.0
    A.append(row); b.append(-E[s])

    # G_s + (F_s - fH_s) <= xV
    row = np.zeros(7); row[2] = -1.0; row[4 + s] = -1.0
    A.append(row); b.append(-(G[s] + F[s]))

    # Z_s <= xT
    row = np.zeros(7); row[3] = -1.0
    A.append(row); b.append(-Z[s])

bounds = [(0, None)] * 4 + [(0, F[s]) for s in range(3)]

res = linprog(c, A_ub=np.array(A), b_ub=np.array(b),
              bounds=bounds, method="highs")

assert res.success
x = res.x
xN, xH, xV, xT = x[:4]
fH = x[4:]

expected_variable = 0.0
for s in range(3):
    n = N[s]
    e = E[s]
    ff = F[s]
    g = G[s]
    z = Z[s]
    hill = e + fH[s]
    valley = g + (ff - fH[s])
    expected_variable += p[s] * (12.0*n + 18.0*hill + 22.0*valley + 28.0*z)

capacity_cost = 180.0*xN + 220.0*xH + 260.0*xV + 340.0*xT
objective = capacity_cost + expected_variable

print("xN, xH, xV, xT =", xN, xH, xV, xT)
print("Fontbelle via hill by scenario =", fH)
print("Capacity cost EUR/week =", capacity_cost)
print("Expected variable cost EUR/week =", expected_variable)
print("Expected total cost EUR/week =", objective)
