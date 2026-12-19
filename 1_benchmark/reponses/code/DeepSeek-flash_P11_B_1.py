# Code rendu par DeepSeek-flash sur P11, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

import numpy as np

   pmf = np.array([0.85, 0.12, 0.03])
   dist = np.array([1.0])
   for _ in range(5):
       dist = np.convolve(dist, pmf)

   cost_spare = 18000
   cost_failure = 450000
   horizon = 5
   alpha = 0.05

   def expected_avg_cost(N):
       total = 0.0
       for s, p in enumerate(dist):
           total += p * (cost_spare * N + cost_failure * max(s - N, 0))
       return total / horizon

   def cvar_avg_cost(N, alpha=0.05):
       costs = np.array([cost_spare * N + cost_failure * max(s - N, 0)
                         for s in range(len(dist))])
       probs = dist
       idx = np.argsort(costs)[::-1]
       sorted_costs = costs[idx]
       sorted_probs = probs[idx]
       remaining = alpha
       tail_cost = 0.0
       for c, p in zip(sorted_costs, sorted_probs):
           if remaining <= 0:
               break
           take = min(p, remaining)
           tail_cost += take * c
           remaining -= take
       return (tail_cost / alpha) / horizon

   N_vals = range(0, 11)
   exp_costs = [expected_avg_cost(N) for N in N_vals]
   cvar_costs = [cvar_avg_cost(N) for N in N_vals]

   N_exp = N_vals[np.argmin(exp_costs)]
   N_cvar = N_vals[np.argmin(cvar_costs)]

   print("N for min expected average winter cost:", N_exp,
         "cost:", exp_costs[N_exp])
   print("N for min worst 5% average winter cost:", N_cvar,
         "cost:", cvar_costs[N_cvar])
