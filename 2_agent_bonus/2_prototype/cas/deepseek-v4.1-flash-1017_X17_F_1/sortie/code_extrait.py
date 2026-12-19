demand = [240, 300, 275, 300, 220, 300, 295, 340, 260, 340, 300, 340]
price = 11
cost = 4
salvage = 0

def profit(q, d):
    sold = min(q, d)
    leftover = max(q - d, 0)
    return price * sold + salvage * leftover - cost * q

candidates = range(0, max(demand) + 11, 10)
q_best = max(candidates, key=lambda q: sum(profit(q, d) for d in demand))
expected_profit = sum(profit(q_best, d) for d in demand) / len(demand)

print("Q =", q_best)
print("Expected profit =", expected_profit)