# Methodology — Vision-2030 Labor-Market Simulator

## 1. Stocks and flows

Let $E_t$ be the count of employed agents at time $t$, $U_t$ the unemployed count, and $N = E_t + U_t = 1{,}000$ the total population (closed system in v0.1). Then:

$$
\begin{aligned}
E_{t+1} &= E_t - S_t - D_t + R_t \\
U_{t+1} &= U_t + S_t + D_t - R_t
\end{aligned}
$$

where $S_t$ are baseline separations, $D_t$ AI-driven displacements, and $R_t$ re-employments.

Per-period probabilities:

$$
\begin{aligned}
\Pr(\text{separate} \mid \text{employed}) &= s = \texttt{baseline\_separation} \\
\Pr(\text{displaced} \mid \text{employed}) &= d = \texttt{ai\_displacement\_rate} \\
\Pr(\text{re-employ} \mid \text{unemployed}) &= \min(r + \tau,\, 0.99), \quad \tau = \texttt{training\_subsidy}
\end{aligned}
$$

A fraction $q_{\text{ICT}} + q_{\text{health}}$ of newly-employed agents is routed into ICT / Healthcare per the hiring-quota lever.

## 2. Sector transitions

Conditional on remaining employed, each agent draws a new sector from the row of the transition matrix $\mathbf{P}$:

$$ \Pr(\text{sector}_{t+1} = j \mid \text{sector}_t = i, \text{employed}_t = 1) = P_{ij} $$

with $\sum_j P_{ij} = 1$ and a high diagonal (~0.94) so most workers stay put each month.

## 3. Monte-Carlo confidence intervals

For each scenario, run $R$ independent replicates with seeds $\{s_0, s_0+1, \dots, s_0+R-1\}$. For each time $t$ and sector $j$, the empirical 95% CI is:

$$ [\hat q_{0.025}(\{e_{r,t,j}\}_{r=1}^{R}),\, \hat q_{0.975}(\{e_{r,t,j}\}_{r=1}^{R})] $$

The CI half-width converges as $R^{-1/2}$ — we expose `replicates` so the analyst can trade compute for tightness.

## 4. Lever semantics

| Lever | Effect |
|-------|--------|
| `training_subsidy` $\tau \in [0, 0.5]$ | Adds to baseline re-employ probability |
| `hiring_quota_ict` $q_{\text{ICT}}$ | Fraction of new hires routed into ICT |
| `hiring_quota_health` $q_{\text{health}}$ | Fraction of new hires routed into Healthcare |
| `ai_displacement_rate` $d \in [0, 0.5]$ | Per-step prob of an employed agent being displaced |

Lever combinations are independent in v0.1; interaction effects are an obvious future extension.

## 5. Calibration to real data

Replace `SECTOR_MIX` and the diagonal of $\mathbf{P}$ with values derived from Dubai Statistics Center sector employment by industry. Replace `baseline_separation` and `baseline_reemploy` with monthly hire / separation rates from the same source.

## 6. References
- Hommes, *Heterogeneous Agent Models in Economics and Finance*, Handbook of Computational Economics, 2006.
- Axtell & Farmer, *Agent-Based Modeling in Economics and Finance*, J. Econ. Lit., forthcoming.
- WEF, *Future of Jobs Report 2023* (AI-displacement rate priors).
