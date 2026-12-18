from math import ceil

p = [(0.5, 800), (0.3, 1100), (0.2, 1500)]
capacity_per_van_per_week = 50 * 2 * 5  # 500 boxes/week
courier_price = 6.5
courier_cap = 300
cancel_cost = 11
weeks = 13
lease_cost_per_van_quarter = 3800 * 3  # 3 months in the quarter

def weekly_logistics_cost(excess):
    courier = min(max(excess, 0), courier_cap)
    cancelled = max(excess - courier_cap, 0)
    return courier * courier_price + cancelled * cancel_cost

best = None
max_demand = max(d for _, d in p)
max_n = ceil(max_demand / capacity_per_van_per_week)

for n in range(max_n + 2):
    lease_cost = n * lease_cost_per_van_quarter
    expected_weekly_cost = sum(
        prob * weekly_logistics_cost(max(d - n * capacity_per_van_per_week, 0))
        for prob, d in p
    )
    total_cost = lease_cost + weeks * expected_weekly_cost
    if best is None or total_cost < best[0]:
        best = (total_cost, n, expected_weekly_cost)

objective_value, optimal_vans, expected_weekly_cost = best

print("optimal_vans =", optimal_vans)
print("expected_total_quarterly_cost_EUR =", objective_value)