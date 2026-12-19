pG = 14/40
pF_given_G = 0.70       # P(F | G)
pG_given_F = 0.80       # P(G | F)

pG_and_F = pG * pF_given_G
pF = pG_and_F / pG_given_F
pU = 1 - pF
pG_given_U = (pG - pG_and_F) / pU

drill_cost = 400_000
stim_cost = 150_000
stim_success = 0.35

good_value = 1_500_000
poor_value = 100_000
stim_success_value = 450_000

sell_no_survey = 120_000
sell_F = 300_000
sell_U = 40_000
survey_cost = 95_000

poor_no_stim = poor_value - drill_cost
poor_stim = (stim_success * stim_success_value
             + (1 - stim_success) * poor_value
             - drill_cost - stim_cost)

stimulate = 1 if poor_stim > poor_no_stim else 0
poor_payoff = max(poor_no_stim, poor_stim)

def drill_ev(p_good):
    return p_good * (good_value - drill_cost) + (1 - p_good) * poor_payoff

D0 = drill_ev(pG)
DF = drill_ev(pG_given_F)
DU = drill_ev(pG_given_U)

d0 = 1 if D0 >= sell_no_survey else 0
dF = 1 if DF >= sell_F else 0
dU = 1 if DU >= sell_U else 0

value_no_survey = max(sell_no_survey, D0)
value_F = max(sell_F, DF)
value_U = max(sell_U, DU)
value_survey = -survey_cost + pF * value_F + pU * value_U

commission = 1 if value_survey > value_no_survey else 0
objective = max(value_no_survey, value_survey)

print("commission_survey =", commission)
print("drill_without_survey =", d0)
print("drill_after_favourable =", dF)
print("drill_after_unfavourable =", dU)
print("stimulate_poor_well =", stimulate)
print("objective_value_EUR =", objective)