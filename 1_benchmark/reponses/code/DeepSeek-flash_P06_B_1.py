# Code rendu par DeepSeek-flash sur P06, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

departures = [
    19, 23, 17, 26, 21, 30, 22, 18, 25, 24,
    20, 28, 16, 27, 23, 21, 29, 19, 24, 22,
    26, 31, 18, 25, 20, 23, 27, 22, 24, 21
]

cost_per_bike = 0.90
n = len(departures)
allowed_failures = int(0.10 * n)  # 3 out of 30

for B in range(35):
    failures = sum(d > B for d in departures)
    if failures <= allowed_failures:
        objective = cost_per_bike * B
        print("Bikes left per night:", B)
        print("Objective value (EUR/day):", objective)
        print("Empirical stockout days:", failures)
        break
