scenarios = [(250, 90), (250, 150), (400, 90), (400, 150)]
prob = 0.25
capacity = 500

ski_cost, board_cost = 180, 220
ski_rent, board_rent = 520, 600
ski_salvage, board_salvage = 90, 100

max_ski_demand = 400
max_board_demand = 150

def scenario_rentals(x, y, ski_demand, board_demand):
    # Relative rental contributions imply snowboards first:
    # snowboard: 600 - 100 = 500; skis: 520 - 90 = 430.
    r_board = min(y, board_demand, capacity)
    r_ski = min(x, ski_demand, capacity - r_board)
    return r_ski, r_board

best_value = float("-inf")
best_decision = None

# Buying beyond maximum possible demand cannot be profitable,
# because purchase price exceeds salvage value in both cases.
for x in range(max_ski_demand + 1):
    for y in range(max_board_demand + 1):
        profit = -ski_cost * x - board_cost * y

        for ski_demand, board_demand in scenarios:
            r_ski, r_board = scenario_rentals(
                x, y, ski_demand, board_demand
            )

            scenario_profit = (
                ski_rent * r_ski
                + board_rent * r_board
                + ski_salvage * (x - r_ski)
                + board_salvage * (y - r_board)
            )
            profit += prob * scenario_profit

        if profit > best_value:
            best_value = profit
            best_decision = (x, y)

print(f"Buy {best_decision[0]} pairs of skis and "
      f"{best_decision[1]} snowboards.")
print(f"Expected profit: {best_value:.2f} EUR")