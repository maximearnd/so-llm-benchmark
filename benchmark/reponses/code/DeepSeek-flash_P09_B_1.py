# Code rendu par DeepSeek-flash sur P09, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

Q = 18.0                  # GWh
   price_fwd = 118.0         # EUR/MWh
   spot = [71.0, 88.0, 112.0, 185.0, 340.0]
   probs = [0.40, 0.25, 0.20, 0.10, 0.05]
   tail = 0.05
   MWh_per_GWh = 1000.0

   def cvar95(n):
       costs = [MWh_per_GWh * (price_fwd * n + s * (Q - n)) for s in spot]
       # Average of the worst 5% probability mass
       pairs = sorted(zip(costs, probs), key=lambda x: x[0], reverse=True)
       remaining = tail
       total = 0.0
       for cost, prob in pairs:
           take = min(prob, remaining)
           total += take * cost
           remaining -= take
           if remaining <= 1e-12:
               break
       return total / tail

   best_n = None
   best_obj = float("inf")
   for n in range(19):
       obj = cvar95(n)
       if obj < best_obj - 1e-9:
           best_obj = obj
           best_n = n

   print("forward_blocks =", best_n)
   print("objective_CVaR95_EUR =", best_obj)
