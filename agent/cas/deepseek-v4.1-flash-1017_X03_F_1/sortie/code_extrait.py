G = 0.35
pF_G = 0.70
pG_F = 0.80

pF = (G * pF_G) / pG_F
pU = 1 - pF
pG_U = (G * (1 - pF_G)) / pU

R_G = 1_500_000 - 400_000
R_P_no = 100_000 - 400_000
R_P_stim = 0.35 * 450_000 + 0.65 * 100_000 - 400_000 - 150_000

stim = int(R_P_stim > R_P_no)
R_P = max(R_P_no, R_P_stim)

V0_drill = G * R_G + (1 - G) * R_P
V0_sell = 120_000
d0 = int(V0_drill > V0_sell)

VF_drill = pG_F * R_G + (1 - pG_F) * R_P
VF_sell = 300_000
dF = int(VF_drill > VF_sell)

VU_drill = pG_U * R_G + (1 - pG_U) * R_P
VU_sell = 40_000
dU = int(VU_drill > VU_sell)

V0 = max(V0_drill, V0_sell)
VS = -95_000 + pF * max(VF_drill, VF_sell) + pU * max(VU_drill, VU_sell)

s = int(VS > V0)
objective = max(V0, VS)

print("commission_survey =", s)
print("drill_without_survey =", d0)
print("drill_if_favourable =", dF)
print("drill_if_unfavourable =", dU)
print("stimulate_if_poor =", stim)
print("objective =", round(objective, 2), "EUR")