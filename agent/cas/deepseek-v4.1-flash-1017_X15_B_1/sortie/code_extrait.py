D = [200, 350, 500, 700]
p = [0.3, 0.4, 0.2, 0.1]
blocks = list(range(0, 701, 50))
cR, cT, cS = 400.0, 1300.0, 3600.0
T = 150.0

def cost(x, d):
    shortage = max(d - x, 0.0)
    y = min(shortage, T)
    z = max(shortage - T, 0.0)
    return cR*x + cT*y + cS*z

opt_cost, opt_x = min(
    (sum(pr * cost(x, d) for d, pr in zip(D, p)), x)
    for x in blocks
)

ration_prob = sum(
    pr for d, pr in zip(D, p)
    if max(d - opt_x - T, 0.0) > 0
)

meanD = sum(d * pr for d, pr in zip(D, p))
det_cost, avg_x = min((cost(x, meanD), x) for x in blocks)
avg_plan_expected = sum(pr * cost(avg_x, d) for d, pr in zip(D, p))
saving = avg_plan_expected - opt_cost

perfect_expected = sum(
    pr * min(cost(x, d) for x in blocks)
    for d, pr in zip(D, p)
)
evpi = opt_cost - perfect_expected

print("x* =", opt_x)
print("minimum expected cost =", opt_cost)
print("ration probability =", ration_prob)
print("average-deficit plan x =", avg_x)
print("saving vs average-deficit plan =", saving)
print("perfect forecast value =", evpi)