### 1. Timeline

1. **November, before December weather is known:**  
   Rent snow cannons. At this point the organisation knows the piste data, attendance response, probabilities of good/poor December snow, conditional busy/quiet probabilities, and all costs. It does **not** know whether December will bring good snow, nor whether the winter will be busy or quiet.

2. **End of December, after observing December snow:**  
   Hire instructors for the whole season. At this point the organisation knows whether December had good or poor snow. It knows the resulting probability of a busy winter: 80% after good snow, 20% after poor snow. It still does **not** know whether the winter will actually be busy or quiet.

3. **By mid-January, after observing whether the winter is busy or quiet:**  
   Decide whether to bring in agency instructors for the rest of the season. At this point the organisation knows December snow, whether the winter is busy or quiet, how many cannons were rented, how many instructors were already hired, and therefore realised skier-day and lesson demand.

4. **January–February:**  
   Skier-days and lessons actually occur; margins are realised and unstaffed lessons are lost.

### 2. Unknowns

- **December snow:** good with probability \(1/2\), poor with probability \(1/2\).
- **Type of winter, conditional on December:**
  - good December: busy with probability \(0.8\), quiet with probability \(0.2\);
  - poor December: busy with probability \(0.2\), quiet with probability \(0.8\).
- Thus the joint probabilities are:
  \[
  P(G,B)=0.4,\quad P(G,Q)=0.1,\quad P(P,B)=0.1,\quad P(P,Q)=0.4.
  \]
- Attendance is then deterministic conditional on December and winter type:
  - normal busy attendance \(=50{,}000\) skier-days;
  - normal quiet attendance \(=20{,}000\) skier-days;
  - after a good December all pistes are open, so the fraction is 1;
  - after a poor December the fraction open depends on the number of cannons.
- Lesson demand is deterministic at \(15\%\) of skier-days. Randomness therefore enters through December snow and winter type only.

### 3. Decision variables

- \(n\): number of cannons rented; integer \(0\le n\le 8\); chosen in November.
- \(m_G\): number of instructors hired at end-December if December snow was good; nonnegative integer; chosen after observing good December but before knowing busy/quiet.
- \(m_P\): number of instructors hired at end-December if December snow was poor; nonnegative integer; chosen after observing poor December but before knowing busy/quiet.
- \(a_{D,W}\): number of agency instructors brought in by mid-January under December outcome \(D\in\{G,P\}\) and winter outcome \(W\in\{B,Q\}\); nonnegative integer; chosen after both are known.

### 4. Requirements

- **Timing of cannon decision is a firm requirement:** “Cannons must be rented in November, before anyone knows how December will turn out.”
- **At most one useful cannon per lower piste:** “one cannon keeps one lower piste open”; there are 8 lower pistes, so \(0\le n\le 8\). Installing more would not open another lower piste and is not useful.
- **Instructor capacity is a firm limit:** “An instructor can give at most 600 lessons over the season.” Agency instructors have “the same capacity of 600 lessons.”
- **Unstaffed lessons are not required to be covered:** “lessons that cannot be staffed are lost.” Thus full coverage is a trade-off against instructor cost, not a hard requirement.
- **Timing of instructor hires is firm:** “Instructors are hired at the end of December, once the December snow is known”; agency staff can be brought in only by mid-January.
- **No fixed budget constraint is stated:** costs and revenues are to be traded off.
- **Principal objective is firm as an objective rather than a constraint:** the director wants “the highest expected margin over the season.”

### 5. Objective

Maximise expected seasonal margin in EUR:
\[
\mathbb E[
10\times\text{skier-days}
+30\times\text{staffed lessons}
-\text{cannon rental costs}
-\text{regular instructor costs}
-\text{agency instructor costs}
].
\]
The direction is **maximisation**.

### 6. Model

Let the incremental attendance percentages be
\[
\delta=(0.14,0.12,0.10,0.08,0.06,0.05,0.04,0.03).
\]
After poor December snow, the fraction of normal attendance retained by \(n\) cannons is
\[
f_P(n)=0.38+\sum_{i=1}^{n}\delta_i,
\]
so
\[
f_P(0),\ldots,f_P(8)=0.38,0.52,0.64,0.74,0.82,0.88,0.93,0.97,1.00.
\]
After good December snow, \(f_G=1\). Let \(N_B=50{,}000\) and \(N_Q=20{,}000\).

For \(D\in\{G,P\}\) and \(W\in\{B,Q\}\), define
\[
S_{DW}(n)=N_W f_D(n),\qquad L_{DW}(n)=0.15S_{DW}(n).
\]
Let \(y_{DW}\) be lessons actually staffed. The optimisation problem is

\[
\max_{n,m_G,m_P,a_{DW},y_{DW}}
\left[
-14{,}000n
+\sum_{D\in\{G,P\}}P(D)
\left\{
-6{,}000m_D
+\sum_{W\in\{B,Q\}}p(W\mid D)
\left[
10S_{DW}(n)+30y_{DW}-10{,}500a_{DW}
\right]
\right\}
\right]
\]
subject to
\[
\begin{aligned}
0&\le n\le 8,\qquad n,m_G,m_P,a_{DW}\in\mathbb Z_{\ge0},\\
0&\le y_{DW}\le L_{DW}(n),\\
y_{DW}&\le 600(m_D+a_{DW}),\\
P(G)&=P(P)=0.5,\\
p(B\mid G)&=0.8,\quad p(Q\mid G)=0.2,\\
p(B\mid P)&=0.2,\quad p(Q\mid P)=0.8.
\end{aligned}
\]
Because the objective is maximised, \(y_{DW}\) will equal
\[
y_{DW}=\min\bigl(L_{DW}(n),\,600(m_D+a_{DW})\bigr).
\]

### 7. Code

```python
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
```

The resulting optimum is \(n=3\), \(m_G=13\), \(m_P=4\), with expected margin \(359{,}790\) EUR.

### 8. Answer

The resort should:

- rent **3 cannons in November**;
- at the end of December:
  - if December brought **good natural snow**, hire **13 instructors**;
  - if December brought **poor natural snow**, hire **4 instructors**;
- by mid-January, bring in **5 agency instructors only if December was poor and the winter turns out busy**; otherwise bring in none.

For comparison, renting 4 cannons gives an expected margin of EUR 359,100, so 3 cannons is better by EUR 690. Two cannons gives EUR 356,950. The optimal expected margin is **EUR 359,790**.

```json
{
  "objective_value": 359790,
  "objective_label": "expected seasonal margin in EUR",
  "decision": {
    "cannons_rented_in_november": 3,
    "instructors_hired_end_december_if_good_snow": 13,
    "instructors_hired_end_december_if_poor_snow": 4
  },
  "sense": "max",
  "model_class": "multi-stage stochastic integer optimization with recourse, solved by exact enumeration",
  "assumptions": [
    "Busy and quiet potential attendance is scaled by the fraction of pistes available after a poor December.",
    "Cannons are installed on distinct lower pistes in the listed order, so the cumulative percentage increments apply.",
    "Each skier-day with a lesson corresponds to one lesson, and fractional expected lesson counts are permitted when applying capacity constraints.",
    "Agency-instructor capacity can be aggregated against remaining total lesson demand; no unspecified split of lessons before and after mid-January is imposed.",
    "The objective is risk-neutral expected margin maximisation."
  ]
}
```