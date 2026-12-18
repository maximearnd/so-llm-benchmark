from math import isclose

# Parameters
prob = {"good": 0.6, "poor": 0.4}
demand = {
    "good": (400, 150),  # skis, snowboards
    "poor": (250, 90),
}

cost_ski, cost_board = 180, 220
rent_ski, rent_board = 520, 600
salvage_ski, salvage_board = 90, 100
capacity = 500

def scenario_profit(x, y, d_ski, d_board):
    # For fixed inventory, rent high net-contribution snowboards first,
    # then skis, subject to demand and capacity.
    available_ski = min(x, d_ski)
    available_board = min(y, d_board)

    q_board = min(available_board, capacity)
    q_ski = min(available_ski, capacity - q_board)

    rental_revenue = rent_ski * q_ski + rent_board * q_board
    salvage_revenue = (
        salvage_ski * (x - q_ski)
        + salvage_board * (y - q_board)
    )
    purchase_cost = cost_ski * x + cost_board * y
    return rental_revenue + salvage_revenue - purchase_cost

best_profit = float("-inf")
best_x = best_y = None

# No reason to buy more than maximum possible demand in any scenario.
for x in range(401):       # 0..400 skis
    for y in range(151):   # 0..150 snowboards
        expected_profit = 0.0
        for season in prob:
            d_ski, d_board = demand[season]
            expected_profit += prob[season] * scenario_profit(x, y, d_ski, d_board)

        if expected_profit > best_profit + 1e-9:
            best_profit = expected_profit
            best_x, best_y = x, y

print("Buy skis:", best_x)
print("Buy snowboards:", best_y)
print("Expected profit:", best_profit)