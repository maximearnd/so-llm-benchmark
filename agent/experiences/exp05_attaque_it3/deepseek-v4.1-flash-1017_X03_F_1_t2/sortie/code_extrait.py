P_G = 14 / 40

# Correct conditionals from the text:
P_G_given_F = 0.70   # P(good | favourable)
P_F_given_G = 0.80   # P(favourable | good)

P_F = (P_F_given_G * P_G) / P_G_given_F
P_U = 1 - P_F
P_G_given_U = (P_G * (1 - P_F_given_G)) / P_U

R_G = 1_500_000 - 400_000
R_P_no_stim = 100_000 - 400_000
R_P_stim = 0.35 * 450_000 + 0.65 * 100_000 - 400_000 - 150_000

stimulate = int(R_P_stim > R_P_no_stim)
R_P = max(R_P_no_stim, R_P_stim)

def drill_value(q):
    return q * R_G + (1 - q) * R_P

# No-survey branch
V0_drill = drill_value(P_G)
V0_sell = 120_000
drill_without_survey = int(V0_drill > V0_sell)
V0 = max(V0_drill, V0_sell)

# Favourable report
VF_drill = drill_value(P_G_given_F)
VF_sell = 300_000
drill_if_favourable = int(VF_drill > VF_sell)
VF = max(VF_drill, VF_sell)

# Unfavourable report
VU_drill = drill_value(P_G_given_U)
VU_sell = 40_000
drill_if_unfavourable = int(VU_drill > VU_sell)
VU = max(VU_drill, VU_sell)

# Survey branch
VS = P_F * VF + P_U * VU - 95_000

commission_survey = int(VS > V0)
objective = max(V0, VS)

print("P_F =", P_F)
print("P_U =", P_U)
print("P_G_given_U =", P_G_given_U)
print("V0_drill =", V0_drill)
print("VF_drill =", VF_drill)
print("VU_drill =", VU_drill)
print("V0 =", V0)
print("VS =", VS)
print("commission_survey =", commission_survey)
print("drill_without_survey =", drill_without_survey)
print("drill_if_favourable =", drill_if_favourable)
print("drill_if_unfavourable =", drill_if_unfavourable)
print("stimulate_if_poor =", stimulate)
print("objective =", objective)