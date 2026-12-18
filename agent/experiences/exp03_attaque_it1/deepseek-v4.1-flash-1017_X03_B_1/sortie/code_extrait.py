# Values in EUR
good_gross = 1_500_000
poor_gross = 100_000
stim_success_gross = 450_000
drill_cost = 400_000
stim_cost = 150_000
survey_cost = 95_000
sell_no_survey = 120_000
sell_F = 300_000
sell_U = 40_000
p_stim_success = 0.35

prior_good = 14 / 40
p_F_given_good = 0.8
p_good_given_F = 0.7

# Derive survey probabilities
p_F = p_F_given_good * prior_good / p_good_given_F
p_U = 1 - p_F
p_good_F = p_good_given_F
p_good_U = (prior_good - p_F * p_good_F) / p_U

def poor_state_values():
    # Does stimulation help once a poor well has already been found?
    v_no = poor_gross - drill_cost
    v_yes = (
        p_stim_success * (stim_success_gross - drill_cost - stim_cost)
        + (1 - p_stim_success) * (poor_gross - drill_cost - stim_cost)
    )
    if v_no >= v_yes:
        return 0, v_no
    else:
        return 1, v_yes

def drill_value(p_good):
    t, poor_net = poor_state_values()
    good_net = good_gross - drill_cost
    value = p_good * good_net + (1 - p_good) * poor_net
    return value, t

def best_action(p_good, sell_price):
    dv, t = drill_value(p_good)
    if dv >= sell_price:
        return 1, dv, t  # drill
    else:
        return 0, sell_price, t  # sell

# No survey
d0, v0, t0 = best_action(prior_good, sell_no_survey)

# Survey branches
dF, vF, tF = best_action(p_good_F, sell_F)
dU, vU, tU = best_action(p_good_U, sell_U)

v_survey = p_F * vF + p_U * vU - survey_cost
commission = 1 if v_survey >= v0 else 0
best_value = max(v0, v_survey)

# Optimal stimulation choice is the same in all poor-well cases here
best_stim, _ = poor_state_values()

print("commission_survey:", commission)
print("after_favourable_report_drill:", dF)
print("after_unfavourable_report_drill:", dU)
print("stimulate_poor_well:", best_stim)
print("optimal_expected_value_EUR:", best_value)