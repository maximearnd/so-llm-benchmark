import math

alphas = [0.14, 0.12, 0.10, 0.08, 0.06, 0.05, 0.04, 0.03]
states = [
    ('G', 'B', 14/40),
    ('G', 'Q',  2/40),
    ('P', 'B',  6/40),
    ('P', 'Q', 18/40),
]
P_d = {'G': 16/40, 'P': 24/40}
normal = {'B': 50000, 'Q': 20000}

def frac_open(d, c):
    if d == 'G':
        return 1.0
    return 0.38 + sum(alphas[:c])

def skier_days(d, b, c):
    return normal[b] * frac_open(d, c)

def lesson_demand(d, b, c):
    return 0.15 * skier_days(d, b, c)

best_total = -math.inf
best = None

for c in range(6, 9):  # c >= 6 for the tourist-office condition; c <= 8
    opt_i = {}
    opt_actions = {}
    expected_lesson_d = {}

    for d in ['G', 'P']:
        p_d = P_d[d]
        d_states = [(b, p) for (dd, b, p) in states if dd == d]

        best_exp_less = -math.inf
        best_i = None
        best_actions = None

        for i in range(0, 31):
            exp_less = -8000 * i
            actions = {}

            for b, p_db in d_states:
                L = lesson_demand(d, b, c)
                p_b_given_d = p_db / p_d

                best_val = -math.inf
                best_a = None

                for a in range(0, 31):
                    staffed = min(L, 600 * (i + a))
                    val = 30 * staffed - 10500 * a
                    if val > best_val:
                        best_val = val
                        best_a = a

                exp_less += p_b_given_d * best_val
                actions[b] = (best_a, best_val, L)

            if exp_less > best_exp_less:
                best_exp_less = exp_less
                best_i = i
                best_actions = actions

        opt_i[d] = best_i
        opt_actions[d] = best_actions
        expected_lesson_d[d] = best_exp_less

    skier_margin = sum(p * 10 * skier_days(d, b, c) for d, b, p in states)
    lesson_margin = sum(P_d[d] * expected_lesson_d[d] for d in ['G', 'P'])
    total = skier_margin + lesson_margin - 14000 * c

    if total > best_total:
        best_total = total
        best = (c, opt_i, opt_actions, skier_margin, lesson_margin)

c, opt_i, opt_actions, skier_margin, lesson_margin = best

print("Optimal expected net margin EUR:", best_total)
print("Cannons rented in November:", c)
print("Permanent instructors at end December:")
for d in ['G', 'P']:
    print(f"  if December {'good' if d == 'G' else 'poor'}: {opt_i[d]}")
print("Agency instructors in mid-January:")
for d in ['G', 'P']:
    for b in ['B', 'Q']:
        a, val, L = opt_actions[d][b]
        print(f"  snow={d}, demand={b}: hire {a}; lesson demand={L:.2f}")
print("Expected skier-day margin:", skier_margin)
print("Expected lesson net margin after instructor costs:", lesson_margin)