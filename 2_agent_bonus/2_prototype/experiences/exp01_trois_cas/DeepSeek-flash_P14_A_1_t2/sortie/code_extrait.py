D = 520.0
melt_outputs = [180.0, 240.0, 300.0, 340.0]
probs = [0.15, 0.30, 0.35, 0.20]
c_bottled = 310.0
c_melt_fuel = 95.0
c_airdrop = 1200.0
c_salvage = 120.0

def expected_cost(q):
    expected_melt = sum(p * m for m, p in zip(melt_outputs, probs))
    expected_shortage = 0.0
    expected_unused_bottled = 0.0
    for m, p in zip(melt_outputs, probs):
        shortage = max(0.0, D - q - m)
        bottled_needed = max(0.0, D - m)
        unused_bottled = max(0.0, q - bottled_needed)
        expected_shortage += p * shortage
        expected_unused_bottled += p * unused_bottled
    return (c_bottled * q
            + c_melt_fuel * expected_melt
            + c_airdrop * expected_shortage
            - c_salvage * expected_unused_bottled)

q_no_airdrop = max(0.0, D - min(melt_outputs))

candidates = sorted(set([0.0, q_no_airdrop] + [D - m for m in melt_outputs]))
candidates = [q for q in candidates if q >= 0.0]
q_min_cost = min(candidates, key=expected_cost)

cost_no_airdrop = expected_cost(q_no_airdrop)
cost_min = expected_cost(q_min_cost)
extra_cost = cost_no_airdrop - cost_min

print(f"q_no_airdrop = {q_no_airdrop:.2f} m^3")
print(f"q_min_expected_cost = {q_min_cost:.2f} m^3")
print(f"expected cost no-airdrop = {cost_no_airdrop:.2f} EUR")
print(f"expected cost min = {cost_min:.2f} EUR")
print(f"extra cost first vs second = {extra_cost:.2f} EUR")