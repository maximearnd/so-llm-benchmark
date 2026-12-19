price = 11
cost = 4
salvage = 0

games = [
    # (cooked, sold, sold_out, queue)
    (300, 240, False, 0),
    (300, 300, True, 10),
    (300, 275, False, 0),
    (300, 300, True, 60),
    (300, 220, False, 0),
    (300, 300, True, 30),
    (340, 295, False, 0),
    (340, 340, True, 40),
    (340, 260, False, 0),
    (340, 340, True, 5),
    (340, 300, False, 0),
    (340, 340, True, 65),
]

demands = []
for cooked, sold, sold_out, queue in games:
    if sold_out:
        demand = sold + queue
    else:
        demand = sold
    demands.append(demand)

def profit(q, d):
    sold = min(q, d)
    leftover = max(q - d, 0)
    return price * sold + salvage * leftover - cost * q

candidates = range(0, 1000, 10)
best_q = max(
    candidates,
    key=lambda q: sum(profit(q, d) for d in demands)
)
total_expected_profit = sum(profit(best_q, d) for d in demands)
expected_profit = total_expected_profit / len(demands)

print("Reconstructed demands:", demands)
print("Optimal Q:", best_q)
print("Total profit across scenarios:", total_expected_profit)
print("Expected profit per game:", expected_profit)