step = 10

def v3(I, p):
    # p = P(D3 = 400)
    if I <= 200:
        return 6000 + 70 * I
    elif I <= 400:
        return (15 + 85 * p) * I + 17000 * (1 - p)
    else:
        return 15 * I + 17000 * (1 + p)

def stage2(I, r):
    # r = P(D2 = 800)
    target = 800 if r == 0.7 else 700
    S = max(I, target)
    q2 = S - I
    value = -55 * q2
    for D2, prob in [(500, 1 - r), (800, r)]:
        sold = min(S, D2)
        J = max(S - D2, 0)
        p3 = 0.6 if D2 == 800 else 0.3
        value += prob * (100 * sold - 8 * J + v3(J, p3))
    return value, q2

def total_profit(q0):
    value = -40 * q0
    for D1, prob, r in [(500, 0.4, 0.7), (300, 0.6, 0.3)]:
        sold1 = min(q0, D1)
        I1 = max(q0 - D1, 0)
        v2, _ = stage2(I1, r)
        value += prob * (100 * sold1 - 8 * I1 + v2)
    return value

best_value = None
best_q0 = None

for q0 in range(0, 3001, step):
    value = total_profit(q0)
    if best_value is None or value > best_value:
        best_value = value
        best_q0 = q0

q2_if_500 = stage2(max(best_q0 - 500, 0), 0.7)[1]
q2_if_300 = stage2(max(best_q0 - 300, 0), 0.3)[1]

print("September order:", best_q0)
print("End-Nov order if Oct-Nov demand was 500:", q2_if_500)
print("End-Nov order if Oct-Nov demand was 300:", q2_if_300)
print("Expected maximum profit:", best_value)