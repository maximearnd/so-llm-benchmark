scenarios = {
    "good": {"prob": 0.6, "ski_demand": 400, "board_demand": 150},
    "poor": {"prob": 0.4, "ski_demand": 250, "board_demand": 90},
}

capacity = 500
ski_cost, board_cost = 180, 220
ski_rent, board_rent = 520, 600
ski_salvage, board_salvage = 90, 100

max_skis = 400
max_boards = 150

best_profit = float("-inf")
best_decision = None

for x in range(max_skis + 1):
    for y in range(max_boards + 1):
        profit = -ski_cost * x - board_cost * y

        for data in scenarios.values():
            prob = data["prob"]
            dS = data["ski_demand"]
            dB = data["board_demand"]

            # Snowboards have higher rental contribution per capacity unit,
            # so fit snowboards first if the workshop is capacity-constrained.
            rB = min(y, dB, capacity)
            rS = min(x, dS, capacity - rB)

            scenario_profit = (
                ski_rent * rS
                + board_rent * rB
                + ski_salvage * (x - rS)
                + board_salvage * (y - rB)
            )
            profit += prob * scenario_profit

        if profit > best_profit:
            best_profit = profit
            best_decision = (x, y)

print(f"Buy {best_decision[0]} pairs of skis and {best_decision[1]} snowboards.")
print(f"Expected profit: {best_profit:.2f} EUR")