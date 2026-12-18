import numpy as np
from itertools import combinations_with_replacement
from collections import defaultdict

def build_states(N, max_age=5):
    return list(combinations_with_replacement(range(max_age), N))

def transition_prob(state, N, pmf, max_age=5):
    trans = defaultdict(float)
    for D, pD in pmf.items():
        ages = list(state)
        use = min(D, N)
        ages_sorted = sorted(ages)
        remaining = ages_sorted[:-use] if use > 0 else ages_sorted
        aged = [a + 1 for a in remaining]
        aged = [a for a in aged if a < max_age]
        num_new = N - len(aged)
        new_ages = aged + [0] * num_new
        new_ages.sort()
        trans[tuple(new_ages)] += pD
    return dict(trans)

def stationary_distribution(states, trans_func, N, pmf, max_age=5):
    n = len(states)
    idx = {s: i for i, s in enumerate(states)}
    P = np.zeros((n, n))
    for i, s in enumerate(states):
        trans = trans_func(s, N, pmf, max_age)
        for s2, prob in trans.items():
            P[i, idx[s2]] = prob
    A = P.T - np.eye(n)
    A = np.vstack([A, np.ones(n)])
    b = np.zeros(n + 1)
    b[-1] = 1
    pi = np.linalg.lstsq(A, b, rcond=None)[0]
    pi = np.maximum(pi, 0)
    pi = pi / pi.sum()
    return pi

def cost_distribution(N, states, pi, pmf):
    cost_probs = defaultdict(float)
    penalty_probs = defaultdict(float)
    for D, pD in pmf.items():
        pen = 450000 * max(D - N, 0)
        penalty_probs[pen] += pD
    for s, prob_s in zip(states, pi):
        if prob_s == 0: continue
        c_spare = 18000 * s.count(0)
        for pen, p_pen in penalty_probs.items():
            cost_probs[c_spare + pen] += prob_s * p_pen
    return dict(cost_probs)

def cvar(cost_probs, alpha=0.95):
    beta = 1 - alpha
    items = sorted(cost_probs.items(), key=lambda x: -x[0])
    remaining = beta
    total = 0.0
    for cost, prob in items:
        if remaining <= 0:
            break
        take = min(prob, remaining)
        total += take * cost
        remaining -= take
    return total / beta

pmf = {0: 0.85, 1: 0.12, 2: 0.03}
max_N, max_age = 10, 5

best_exp_N, best_exp_cost = None, float('inf')
best_cvar_N, best_cvar_cost = None, float('inf')

for N in range(max_N + 1):
    states = build_states(N, max_age) or [()]
    pi = stationary_distribution(states, transition_prob, N, pmf, max_age)
    cost_probs = cost_distribution(N, states, pi, pmf)
    exp_cost = sum(c * p for c, p in cost_probs.items())
    cvar95 = cvar(cost_probs, 0.95)
    if exp_cost < best_exp_cost:
        best_exp_cost, best_exp_N = exp_cost, N
    if cvar95 < best_cvar_cost:
        best_cvar_cost, best_cvar_N = cvar95, N

print("Optimal N for expected cost:", best_exp_N, "Expected cost:", best_exp_cost)
print("Optimal N for worst 5%:", best_cvar_N, "CVaR95:", best_cvar_cost)