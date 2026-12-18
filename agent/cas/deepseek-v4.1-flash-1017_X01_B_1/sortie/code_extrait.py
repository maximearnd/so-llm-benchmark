from math import ceil

delta = [0.14, 0.12, 0.10, 0.08, 0.06, 0.05, 0.04, 0.03]

def open_fraction(n, dec):
    if dec == "G":
        return 1.0
    return 0.38 + sum(delta[:n])

def best_for_december(dec, n):
    f = open_fraction(n, dec)
    p_busy = 0.8 if dec == "G" else 0.2
    states = [
        ("B", p_busy,     50000 * f),
        ("Q", 1 - p_busy, 20000 * f),
    ]

    max_lessons = max(0.15 * S for _, _, S in states)
    max_m = ceil(max_lessons / 600) + 2

    best_value = -1e100
    best_m = 0
    best_agency = {}

    for m in range(max_m + 1):
        total = -6000 * m   # regular instructor cost, conditional on this December
        agency_choice = {}

        for W, pW, S in states:
            L = 0.15 * S
            best_state_value = -1e100
            best_a = 0

            # More than ceil(L/600) agency instructors can never help.
            for a in range(ceil(L / 600) + 2):
                served = min(L, 600 * (m + a))
                value = 30 * served - 10500 * a
                if value > best_state_value:
                    best_state_value = value
                    best_a = a

            total += pW * (10 * S + best_state_value)
            agency_choice[W] = best_a

        if total > best_value:
            best_value = total
            best_m = m
            best_agency = agency_choice

    return best_value, best_m, best_agency

best = None

for n in range(9):
    value_G, m_G, agency_G = best_for_december("G", n)
    value_P, m_P, agency_P = best_for_december("P", n)

    objective = -14000 * n + 0.5 * value_G + 0.5 * value_P

    if best is None or objective > best["objective"]:
        best = {
            "n": n,
            "objective": objective,
            "m_G": m_G,
            "m_P": m_P,
            "agency_G": agency_G,
            "agency_P": agency_P,
        }

print("Cannons rented in November:", best["n"])
print("Instructors hired after good December:", best["m_G"])
print("Instructors hired after poor December:", best["m_P"])
print("Agency instructors after good December:", best["agency_G"])
print("Agency instructors after poor December:", best["agency_P"])
print(f"Expected seasonal margin: {best['objective']:.2f} EUR")