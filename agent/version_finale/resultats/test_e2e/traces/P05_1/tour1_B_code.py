import numpy as np

Q = np.array([48.0, 62.0, 75.0])  # thousand L/week
p = np.array([0.25, 0.5, 0.25])

if np.any(Q > 70 + 1e-9):
    print("Infeasible:")
    print("Wet-week production = 75.0 thousand L > plant capacity = 70.0 thousand L.")
    print("All milk must reach the plant, with no storage or alternative buyer.")
    print("Therefore no capacity vector satisfies all firm requirements.")
    print("Decision: {}")
    print("Objective value: no finite optimum")
else:
    print("A feasible stochastic capacity problem could be solved here.")