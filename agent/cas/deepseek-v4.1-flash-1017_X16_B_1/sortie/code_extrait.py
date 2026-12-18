import numpy as np
from scipy.optimize import linprog

orders = [
    (612, 380), (540, 455), (700, 310), (455, 520),
    (580, 410), (630, 470), (390, 300), (720, 560),
    (505, 395), (660, 340), (470, 610), (598, 445),
    (530, 365), (690, 505), (420, 430), (610, 590),
    (575, 320), (480, 470), (745, 415), (555, 535),
    (640, 385), (500, 350), (685, 480), (600, 400)
]
n = len(orders)
dim = 1 + 3*n

def ip(s): return 1 + 3*s
def iq(s): return 1 + 3*s + 1
def io(s): return 1 + 3*s + 2

# Minimize negative profit:
# profit = -40R + (1/n) sum(30x + 45y - 70o)
c = np.zeros(dim)
c[0] = 40.0
for s, (p, q) in enumerate(orders):
    c[ip(s)] = -30.0 / n
    c[iq(s)] = -45.0 / n
    c[io(s)] =  70.0 / n

A = []
b = []

for s, (p, q) in enumerate(orders):
    # x_s <= p_s
    row = np.zeros(dim)
    row[ip(s)] = 1.0
    A.append(row); b.append(p)

    # y_s <= q_s
    row = np.zeros(dim)
    row[iq(s)] = 1.0
    A.append(row); b.append(q)

    # 0.5 x_s + 0.8 y_s <= R + o_s
    # 0.5 x_s + 0.8 y_s - R - o_s <= 0
    row = np.zeros(dim)
    row[0] = -1.0
    row[ip(s)] = 0.5
    row[iq(s)] = 0.8
    row[io(s)] = -1.0
    A.append(row); b.append(0.0)

bounds = [(0, None)]  # R
for _ in range(n):
    bounds += [(0, None), (0, None), (0, 100)]

res = linprog(
    c,
    A_ub=np.array(A),
    b_ub=np.array(b),
    bounds=bounds,
    method="highs"
)

print("success:", res.success)
print("reserved_machine_hours =", res.x[0])
print("expected_monthly_profit_EUR =", -res.fun)