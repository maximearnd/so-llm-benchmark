import numpy as np
from scipy.optimize import linprog

T = np.array([48.0, 62.0, 75.0])   # thousand L/week
p = np.array([0.25, 0.50, 0.25])

# Fixed group quantities by scenario
N = 0.55 * T   # northern run
E = 0.15 * T   # Eyzac on hill
F = 0.15 * T   # Fontbelle
G = 0.15 * T   # Gazeau on valley
Z = 0.45 * T   # all southern milk on trunk

# Variables:
# xN, xH, xV, xT,
# fH_dry, fV_dry, fH_ord, fV_ord, fH_wet, fV_wet
nvar = 4 + 2 * 3
c = np.zeros(nvar)
c[:4] = [180.0, 220.0, 260.0, 340.0]

const = 0.0
for s in range(3):
    c[4 + 2*s] = p[s] * 18.0
    c[5 + 2*s] = p[s] * 22.0
    const += p[s] * (12.0*N[s] + 18.0*E[s] + 22.0*G[s] + 28.0*Z[s])

A_ub = []
b_ub = []
A_eq = []
b_eq = []

for s in range(3):
    # N_s <= xN
    row = np.zeros(nvar); row[0] = -1.0
    A_ub.append(row); b_ub.append(-N[s])

    # E_s + fH_s <= xH
    row = np.zeros(nvar); row[1] = -1.0; row[4 + 2*s] = 1.0
    A_ub.append(row); b_ub.append(-E[s])

    # G_s + fV_s <= xV
    row = np.zeros(nvar); row[2] = -1.0; row[5 + 2*s] = 1.0
    A_ub.append(row); b_ub.append(-G[s])

    # Z_s <= xT
    row = np.zeros(nvar); row[3] = -1.0
    A_ub.append(row); b_ub.append(-Z[s])

    # Plant absorption: N_s + Z_s = T_s <= 70
    # This is a constant row. If 70 - T_s < 0, the LP is infeasible.
    row = np.zeros(nvar)
    A_ub.append(row); b_ub.append(70.0 - (N[s] + Z[s]))

    # Fontbelle split: fH_s + fV_s = F_s
    row = np.zeros(nvar); row[4 + 2*s] = 1.0; row[5 + 2*s] = 1.0
    A_eq.append(row); b_eq.append(F[s])

bounds = [(0.0, None)] * nvar

res = linprog(
    c,
    A_ub=np.array(A_ub), b_ub=np.array(b_ub),
    A_eq=np.array(A_eq), b_eq=np.array(b_eq),
    bounds=bounds,
    method="highs"
)

if not res.success:
    print("Status: infeasible")
    print("No capacity plan satisfies all requirements in every scenario.")
    print("Wet-week total output =", T[2], "thousand L/week; plant limit = 70.")
else:
    xN, xH, xV, xT = res.x[:4]
    f = res.x[4:].reshape(3, 2)
    print("xN, xH, xV, xT =", xN, xH, xV, xT)
    print("Fontbelle via hill/valley by scenario =", f)
    print("Expected total cost EUR/week =", res.fun + const)