# Code rendu par DeepSeek-flash sur P15, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

import numpy as np
from scipy.optimize import linprog

conversion = [0.7, 0.9, 1.0]

# Variables: x, b0,b1,b2, e0,e1,e2
# Objective: 14x + (1/3) sum(95*b_s - 9*e_s)
c_obj = [14.0] + [95.0 / 3.0] * 3 + [-9.0 / 3.0] * 3

A_eq = []
b_eq = []

for i, c in enumerate(conversion):
    row = [0.0] * 7
    row[0] = c          # c_s * x
    row[1 + i] = 1.0    # + b_s
    row[4 + i] = -1.0   # - e_s
    A_eq.append(row)
    b_eq.append(600.0)

bounds = [(0, 600)] + [(0, None)] * 3 + [(0, None)] * 3

res = linprog(
    c_obj,
    A_eq=A_eq,
    b_eq=b_eq,
    bounds=bounds,
    method="highs"
)

print("rights_purchased_MWh =", res.x[0])
print("expected_net_cost_EUR =", res.fun)

# Perfect-information cost
perfect_costs = []
for c in conversion:
    x = 600
    production = c * x
    shortfall = max(0, 600 - production)
    excess = max(0, production - 600)
    cost = 14 * x + 95 * shortfall - 9 * excess
    perfect_costs.append(cost)

perfect_info_expected_cost = np.mean(perfect_costs)
value_of_perfect_information = perfect_info_expected_cost - res.fun

print("perfect_information_expected_cost =", perfect_info_expected_cost)
print("value_of_perfect_information =", value_of_perfect_information)
