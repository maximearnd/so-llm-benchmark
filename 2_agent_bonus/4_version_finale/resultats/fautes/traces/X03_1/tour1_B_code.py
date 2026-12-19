p0 = 14 / 40
p_f_good = 0.70       # P(F | G)
p_good_fav = 0.80     # P(G | F)

pF = p0 * p_f_good / p_good_fav
pU = 1.0 - pF
qF = p_good_fav
qU = p0 * (1.0 - p_f_good) / pU

def poor_continuation(t):
    if t == 0:
        return 100.0
    return -150.0 + 0.35 * 450.0 + 0.65 * 100.0

def drilling_value(q_good, t):
    return (-400.0
            + q_good * 1500.0
            + (1.0 - q_good) * poor_continuation(t))

# Best stimulation choice after observing a poor well
t_best = 1 if poor_continuation(1) > poor_continuation(0) else 0

def drill_or_sell(drill_value, sell_value):
    if drill_value >= sell_value:
        return 1, drill_value       # 1 = drill
    return 0, sell_value            # 0 = sell

d0, value_no_survey = drill_or_sell(
    drilling_value(p0, t_best), 120.0
)

dF, value_F = drill_or_sell(
    drilling_value(qF, t_best), 300.0
)

dU, value_U = drill_or_sell(
    drilling_value(qU, t_best), 40.0
)

value_with_survey = -95.0 + pF * value_F + pU * value_U

if value_with_survey > value_no_survey:
    s, optimum = 1, value_with_survey
else:
    s, optimum = 0, value_no_survey

decisions = {
    "commission_survey": s,
    "drill_if_no_survey": d0,
    "drill_after_favourable": dF,
    "drill_after_unfavourable": dU,
    "stimulate_poor_well": t_best
}

print("Decision:", decisions)
print(f"Maximum expected value: {optimum * 1000:,.2f} EUR")