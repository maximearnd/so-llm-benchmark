# Code rendu par DeepSeek-flash sur P14, strategie B, essai 1.
# NI RELU NI EXECUTE par le script. A lire avant de lancer quoi que ce soit.

D = 520
melter = [(180, 0.15), (240, 0.30), (300, 0.35), (340, 0.20)]
c_bottle = 310
c_melt = 95
c_airdrop = 1200
value_leftover = 120

def cost(B, M):
    required_bottle = D - M
    shortage = max(0, required_bottle - B)
    leftover_bottle = max(0, B - required_bottle)
    return (c_bottle * B + c_melt * M
            + c_airdrop * shortage
            - value_leftover * leftover_bottle)

def expected_cost(B):
    return sum(p * cost(B, M) for M, p in melter)

B_no_airdrop = max(D - M for M, _ in melter)
candidates = sorted({0.0, B_no_airdrop, *[D - M for M, _ in melter]})
B_opt = min(candidates, key=expected_cost)

print("No-airdrop B:", B_no_airdrop)
print("No-airdrop expected cost:", expected_cost(B_no_airdrop))
print("Expected-cost optimal B:", B_opt)
print("Optimal expected cost:", expected_cost(B_opt))
print("Extra cost no-airdrop vs optimal:", expected_cost(B_no_airdrop) - expected_cost(B_opt))
