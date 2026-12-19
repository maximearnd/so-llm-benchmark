import numpy as np

Q = np.array([48.0, 62.0, 75.0])  # thousand L/week
plant_cap = 70.0

if np.any(Q > plant_cap + 1e-9):
    print("Model status: infeasible")
    print("Reason: wet-week production = 75.0 thousand L exceeds plant capacity = 70.0 thousand L.")
    print("All milk must reach the plant; no storage and no alternative buyer is allowed.")
    print("Therefore no finite feasible optimum exists.")
    print("objective_value: 0")
    print("objective_label: no finite optimum because the requirements are infeasible")
    print("decision: {}")
else:
    print("A feasible stochastic capacity problem could be solved here.")