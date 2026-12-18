# Code rendu par DeepSeek-flash sur P01, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

patterns = [
       (12, 6, 0.30),
       (12, 10, 0.20),
       (18, 6, 0.20),
       (18, 10, 0.30),
   ]

   def realized_cost(S, T, A, B):
       usedS = min(S, A)
       unusedS = S - usedS
       remA = A - usedS

       usedTB = min(T, B)
       remT = T - usedTB
       usedTA = min(remA, remT)

       subcontract_sub = remA - usedTA
       subcontract_trans = B - usedTB
       unusedT = remT - usedTA

       return (
           1800 * S + 2600 * T
           - 600 * unusedS
           - 900 * unusedT
           + 4200 * subcontract_sub
           + 5600 * subcontract_trans
       )

   def expected_cost(S, T):
       return sum(p * realized_cost(S, T, A, B) for A, B, p in patterns)

   best_cost, best_S, best_T = min(
       ((expected_cost(S, T), S, T) for S in range(31) for T in range(31)),
       key=lambda item: item[0]
   )

   print("Optimal expected quarterly cost:", best_cost)
   print("Subsonic slots to reserve:", best_S)
   print("Transonic slots to reserve:", best_T)
