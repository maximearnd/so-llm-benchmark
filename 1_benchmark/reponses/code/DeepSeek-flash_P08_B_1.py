# Code rendu par DeepSeek-flash sur P08, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

from collections import defaultdict

   weights = [40, 55, 65, 70, 80, 95, 95, 100, 105, 115, 120]
   p = 0.7
   q = 1 - p

   shuttle_cost = 540
   passengers_per_shuttle = 22 * 4  # 88
   taxi_cost = 26
   alpha = 0.95

   # Distribution of total peak demand S.
   dist = {0: 1.0}
   for w in weights:
       new_dist = defaultdict(float)
       for s, prob in dist.items():
           new_dist[s] += prob * q       # flight is late, contributes 0
           new_dist[s + w] += prob * p   # flight is in peak, contributes w
       dist = dict(new_dist)

   best = None

   max_n = sum(weights) // passengers_per_shuttle + 3
   for n in range(max_n + 1):
       capacity = passengers_per_shuttle * n
       no_taxi_prob = sum(prob for s, prob in dist.items() if s <= capacity)

       if no_taxi_prob + 1e-12 < alpha:
           continue

       expected_excess = sum(
           prob * max(0, s - capacity)
           for s, prob in dist.items()
       )
       expected_cost = shuttle_cost * n + taxi_cost * expected_excess

       if best is None or expected_cost < best[0]:
           best = (expected_cost, n, no_taxi_prob, expected_excess)

   best_cost, best_n, best_prob, best_excess = best
   print("shuttles =", best_n)
   print("expected_total_cost_EUR =", best_cost)
   print("probability_no_taxis =", best_prob)
   print("expected_taxi_passengers =", best_excess)
