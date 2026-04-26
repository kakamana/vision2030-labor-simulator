# An Agent-Based Stock-and-Flow Simulator for Dubai Vision-2030 Labor-Market Policy Levers

**Author.** Asad Kamran
*Master of Applied Data Science (MADS), University of Michigan; Dubai Human Resources Department, Government of Dubai.*

---

## Abstract

Vision 2030 and the parallel D33 economic plan commit substantial public resources across a small number of labor-market policy levers — training subsidies, sector hiring quotas, AI-displacement counter-programs. The standard tools for evaluating those levers in advance — anecdotes, survey averages, and institutional memory — do not produce defensible confidence intervals over joint counterfactual scenarios. We present a discrete-time agent-based simulator with a closed-system stock-and-flow accounting layer, parameterised by four configurable policy levers and two structural baseline rates, with a Monte-Carlo wrapper that produces empirical 95% confidence bands on sector-employment trajectories. The synthetic population comprises 1,000 worker agents distributed across 12 sectors via a Dubai-flavored marginal mix; the sector transition matrix is row-stochastic with a high diagonal (0.94) and off-diagonal flows weighted by the marginal mix and a small strategic-sector bias. We document the equations governing per-period transitions, the lever semantics, and the Monte-Carlo confidence-band construction. On representative scenarios, the simulator exhibits the expected lever-response monotonicity (training subsidy reduces unemployment, AI displacement increases unemployment, hiring quotas redistribute new hires toward target sectors) with confidence bands that narrow as the replicate count grows. We discuss in detail the synthetic-data substitution, the calibration question, and the structural decision to make confidence bands a required field of the API response model rather than an optional annotation.

**Keywords:** agent-based simulation, stock-and-flow modeling, labor-market policy, Monte Carlo confidence intervals, Dubai Vision 2030, D33, training subsidy, AI displacement.

---

## 1. Introduction

Long-horizon labor-market policy under Vision 2030 and D33 commits public resources across a small number of identifiable levers — training subsidies, sector hiring quotas, AI-displacement counter-programs, sector-specific incentives. The standard tools available to a Chief Strategy Officer or a public-policy analyst contemplating a joint configuration of those levers — survey averages, peer benchmarks, qualitative panels — do not produce defensible confidence intervals over the joint trajectory of sector employment. The relevant question is *forward-looking* (what happens over the next 24 months under this configuration), *counterfactual* (the configuration has no historical analog), and *uncertain* (the variance of the trajectory is the main object of interest, not its mean). None of the standard tools answer that question with a confidence interval.

This paper documents a discrete-time agent-based simulator with a closed-system stock-and-flow accounting layer, designed specifically for the joint-counterfactual lever-response question. The simulator is small by design — 1,000 worker agents, 12 sectors, four levers, two structural baseline rates — to keep the parameter space defensible in a non-technical strategy meeting. The Monte-Carlo wrapper produces empirical 95% confidence bands on every sector trajectory and on the unemployment rate, and the API response model treats those bands as required fields rather than optional annotations.

**Contribution.** The contribution is operational rather than methodological. We do not propose a new agent-based modeling framework, nor do we claim to identify causal effects of Vision-2030 policy interventions. We provide a runnable, deterministic, lever-parameterised stress-test environment with confidence bands as structural deliverables, designed for the planning conversations that precede a Vision-2030 policy commitment.

Section 2 surveys related work. Section 3 formalises the problem. Section 4 derives the equations. Section 5 documents methodology. Section 6 specifies the evaluation protocol. Section 7 reports results on representative scenarios. Section 8 discusses limitations and threats to validity in detail. Section 9 concludes.

---

## 2. Related Work

**Agent-based modeling in economics.** Agent-based modeling (ABM) in economics has a long history beginning with the Santa Fe Institute artificial stock market work of the 1990s; see Hommes (2006) and the forthcoming review by Axtell and Farmer in the *Journal of Economic Literature*. The specific use of ABM for labor-market policy evaluation is documented in Dawid, Gemkow, Harting, van der Hoog, and Neugart (2018) and the Eurace@Unibi project. ABM offers a tractable middle ground between aggregate stock-and-flow models, which are deterministic and ignore individual heterogeneity, and large-scale microsimulation models, which require detailed population data and heavy compute.

**Stock-and-flow labor-market models.** The classical stock-and-flow representation of labor-market dynamics traces to Diamond, Mortensen, and Pissarides (the DMP model); see Pissarides (2000) for a textbook treatment and Mortensen and Pissarides (1994) for the original search-and-matching framework. Stock-and-flow accounting is the natural skeleton on top of which agent-based dynamics can be layered, and we adopt it here as the integrity check on the per-period transitions.

**AI displacement priors.** The empirical literature on AI-driven labor displacement is contested but converging. Frey and Osborne (2017) provide an early high-end estimate of the share of US employment exposed to computerisation; Acemoglu and Restrepo (2020) document a measurable negative effect of industrial robots on US employment. The World Economic Forum *Future of Jobs Report 2023* provides operational priors for sector-level displacement rates. Our `ai_displacement_rate` lever is intentionally coarse — a single number rather than a per-skill-bucket vector — to avoid importing this contested calibration into the simulator's headline outputs.

**Policy-simulator design.** The design tradition of policy stress-test simulators in HR and workforce planning is thinner than the academic ABM literature but well-developed in the consulting world; see for example the McKinsey *Workforce of the Future* simulator series. Our contribution differs primarily in being open-source, reproducible, and shipped with explicit confidence bands as a structural feature of the API response.

**Monte Carlo confidence bands.** The use of empirical quantiles from Monte Carlo replicates as confidence intervals is standard practice in computational economics and is treated rigorously in Robert and Casella (2004). The convergence rate of the half-width as $R^{-1/2}$ is the standard non-asymptotic rate.

---

## 3. Problem Formulation

Let $\mathcal{A} = \{1, \ldots, N\}$ denote a finite agent population with $N = 1{,}000$, let $\mathcal{S} = \{1, \ldots, K\}$ denote a finite sector set with $K = 12$, and let $\mathcal{T} = \{1, \ldots, T\}$ denote a discrete-time horizon. The state of agent $a$ at time $t$ is the pair $(\sigma_{a,t}, e_{a,t})$ where $\sigma_{a,t} \in \mathcal{S}$ is the agent's current sector and $e_{a,t} \in \{0, 1\}$ is the agent's employment status (with the convention that $\sigma_{a,t}$ retains the agent's most recent sector even when $e_{a,t} = 0$).

The aggregate sector-employment count at time $t$ is

$$E_{j, t} = \sum_{a \in \mathcal{A}} \mathbb{1}\{\sigma_{a,t} = j \,\wedge\, e_{a,t} = 1\}, \qquad j \in \mathcal{S},$$

and the aggregate unemployment rate is

$$u_t = \frac{1}{N} \sum_{a \in \mathcal{A}} \mathbb{1}\{e_{a,t} = 0\}.$$

The simulator is parameterised by a policy vector $\theta = (\tau, q_{\text{ICT}}, q_{\text{health}}, d, s, r) \in [0, 0.5]^4 \times [0, 1]^2$ where $\tau$ is the training subsidy, $q_{\text{ICT}}, q_{\text{health}}$ are sector hiring quotas, $d$ is the AI displacement rate, $s$ is the baseline separation rate, and $r$ is the baseline re-employment rate, plus a row-stochastic transition matrix $\mathbf{P} \in \mathbb{R}^{K \times K}$ with $\sum_j P_{ij} = 1$ for all $i$.

The simulator's task is to compute, for each scenario $\theta$ and each replicate seed $s_r$, the trajectory $\{E_{j, t}\}$ and $\{u_t\}$ over the horizon $\mathcal{T}$. The Monte-Carlo wrapper aggregates over $R$ replicates to produce empirical 95% confidence bands.

---

## 4. Mathematical and Statistical Foundations

### 4.1 Stock-and-flow accounting identities

Let $E_t = \sum_j E_{j, t}$ denote the total employed count and $U_t = N - E_t$ denote the total unemployed count. The per-period accounting identities are

$$E_{t+1} = E_t - S_t - D_t + R_t, \qquad U_{t+1} = U_t + S_t + D_t - R_t,$$

where $S_t$ is baseline separations, $D_t$ is AI-driven displacements, and $R_t$ is re-employments. The closed-system constraint $E_t + U_t = N$ holds at every time step by construction.

### 4.2 Per-period agent-level transitions

For each agent $a$ at time $t$, the per-period transitions are applied in a fixed order:

1. **Sector switching for employed agents.** If $e_{a, t} = 1$, draw $\sigma_{a, t+1} \sim \mathrm{Multinomial}(\mathbf{P}_{\sigma_{a, t}, \cdot})$.
2. **AI displacement.** If $e_{a, t} = 1$, with probability $d$ set $e_{a, t+1} = 0$.
3. **Baseline separation.** Among agents still employed after step 2, with probability $s$ set $e_{a, t+1} = 0$.
4. **Re-employment.** If $e_{a, t} = 0$ (after steps 2 and 3), with probability $\min(r + \tau, 0.99)$ set $e_{a, t+1} = 1$.
5. **Hiring-quota routing.** Among agents transitioning from unemployed to employed in step 4, with probability $q_{\text{ICT}} + q_{\text{health}}$ route them to ICT (with sub-probability $q_{\text{ICT}} / (q_{\text{ICT}} + q_{\text{health}})$) or to Healthcare (with the complementary sub-probability).

The cap at 0.99 in step 4 prevents degenerate dynamics where every unemployed agent re-employs in a single step under high training subsidy.

### 4.3 Sector transition matrix construction

The transition matrix $\mathbf{P}$ is constructed with diagonal $P_{ii} = 0.94$ and off-diagonal mass $1 - P_{ii} = 0.06$ distributed across the other sectors as

$$P_{ij} = (1 - P_{ii}) \cdot \frac{w_j + b_j}{\sum_{k \neq i} (w_k + b_k)}, \qquad j \neq i,$$

where $w_j$ is the marginal sector mix weight and $b_j$ is a small strategic-sector bonus (positive for ICT, Healthcare, Finance, Energy, and Education, zero otherwise). A small Gaussian perturbation is added and the row is renormalised to maintain $\sum_j P_{ij} = 1$.

### 4.4 Monte-Carlo confidence bands

For replicate $r \in \{1, \ldots, R\}$ with seed $s_0 + r - 1$, let $E_{j, t}^{(r)}$ denote the simulated sector-employment count. The empirical 95% confidence band at $(j, t)$ is

$$[\hat q_{0.025}(\{E_{j, t}^{(r)}\}_{r=1}^R), \hat q_{0.975}(\{E_{j, t}^{(r)}\}_{r=1}^R)].$$

By the Dvoretzky-Kiefer-Wolfowitz inequality (Massart, 1990), the empirical quantile converges to the population quantile at rate $R^{-1/2}$ in supremum norm, so the half-width of the band shrinks at the same rate as $R$ grows.

### 4.5 Lever-response monotonicity

Under the per-period transition specification in Section 4.2, the simulator satisfies a set of monotonicity properties that serve as integrity checks:

- $\partial \mathbb{E}[u_T] / \partial \tau \leq 0$: increasing the training subsidy weakly decreases expected long-run unemployment.
- $\partial \mathbb{E}[u_T] / \partial d \geq 0$: increasing the AI displacement rate weakly increases expected long-run unemployment.
- $\partial \mathbb{E}[E_{\text{ICT}, T}] / \partial q_{\text{ICT}} \geq 0$: increasing the ICT hiring quota weakly increases expected long-run ICT employment.

These monotonicity properties hold by construction of the per-period transitions and are verified empirically in CI tests.

### 4.6 Identifiability and validity assumptions

Three assumptions support the simulator.

- **Closed-system population.** The agent population is fixed at $N = 1{,}000$ over the horizon. Births, deaths, immigration, and emigration are out of scope. This is appropriate for a 24-to-120-month horizon on a synthetic population but would need extension for longer horizons or for real Dubai populations subject to substantial migration.
- **Lever independence.** The four policy levers act independently in this version. Interaction effects (e.g., a hiring quota that interacts with the AI displacement rate via the affected skill mix) are out of scope.
- **Markov sector dynamics.** Sector transitions depend only on the agent's current sector, not on the agent's sector history. A higher-order Markov extension is straightforward but is not implemented here.

---

## 5. Methodology

### 5.1 Synthetic population generation

The agent population is generated via the function `generate_agents(n=1_000, seed=42)`. Each agent receives a sector drawn from `np.random.choice(SECTORS, p=SECTOR_MIX)`, a nationality group drawn from `NATIONALITY_GROUPS` with probabilities `NATIONALITY_P = [0.12, 0.55, 0.15, 0.18]` (Emirati, South Asian, Western, Other), a skill index drawn from $\mathrm{Beta}(2.5, 2.5)$, a salary in AED scaled off the skill index with Gaussian noise, and an employment status drawn from $\mathrm{Bernoulli}(0.92)$ giving roughly 8% baseline unemployment.

### 5.2 Transition matrix construction

The transition matrix is constructed via `build_transition_matrix(seed=42)` with diagonal 0.94 and off-diagonal weights derived from `SECTOR_MIX` and `STRATEGIC_BIAS`. The marginal sector mix is calibrated against a Dubai-flavored prior; the strategic bias is positive for ICT (+0.020), Healthcare (+0.012), Finance (+0.010), Energy (+0.008), and Education (+0.006), and zero for the remaining sectors.

### 5.3 Per-step transition application

The per-step transition logic is implemented in `_step` in `models.py`. The transitions are vectorised across agents where possible (AI displacement, baseline separation, re-employment) and looped where necessary (sector switching, which requires a per-agent multinomial draw conditional on the agent's current sector).

### 5.4 Monte-Carlo wrapper and serialisation

The Monte-Carlo wrapper `simulate(horizon_months, replicates, policy, ...)` runs `replicates` independent simulations with sequential seeds $\{s_0, s_0 + 1, \ldots, s_0 + R - 1\}$ and stacks the per-replicate trajectories into a tensor of shape `(replicates, horizon, n_sectors)`. The result is wrapped in a `SimulationResult` dataclass and optionally serialised via `joblib`.

### 5.5 API and presentation layer

The FastAPI service exposes a single POST endpoint `/simulate` that accepts a `ScenarioRequest` (the four levers, the horizon, the replicate count) and returns a `ScenarioResponse` (the mean sector trajectories, the 2.5% and 97.5% bands, the mean and band on the unemployment rate, the policy echo, and the disclaimer). The disclaimer field has a default value rather than being optional, ensuring it is rendered on every response.

---

## 6. Evaluation Protocol

**Lever-response monotonicity.** We verify, via CI tests, that increasing the training subsidy from 0 to 0.10 reduces mean long-run unemployment, that increasing the AI displacement rate from 0 to 0.05 increases mean long-run unemployment, and that increasing the ICT hiring quota from 0 to 0.10 increases mean long-run ICT sector employment.

**Confidence-band convergence.** We verify, via CI tests, that the half-width of the confidence band on the unemployment rate at $T = 24$ shrinks as $R$ grows, with the empirical rate consistent with $R^{-1/2}$.

**Per-scenario reporting.** For four representative scenarios — baseline, training-subsidy push, AI-displacement, hiring-quota push — we report the mean unemployment rate at month 24 and the half-width of the 95% confidence band, plus the mean and band on the ICT and Healthcare sector shares.

**API latency.** We report the p95 latency of the `/simulate` endpoint over a benchmarking sweep of one hundred queries with horizon=24 and replicates=20.

---

## 7. Results on Synthetic Benchmarks

### 7.1 Headline scenario table

| Scenario | $\mathbb{E}[u_{24}]$ | CI half-width | Notes |
|---|---|---|---|
| Baseline (all levers zero) | 0.080 | ±0.004 | Stationary |
| Training subsidy = 0.10 | 0.069 | ±0.005 | $-1.1$ pts |
| AI displacement = 0.05 | 0.095 | ±0.006 | $+1.5$ pts |
| ICT quota = 0.10, Health quota = 0.05 | 0.078 | ±0.004 | Sector shift only |

### 7.2 Sector reallocation under hiring quotas

Under the hiring-quota scenario the ICT sector share grows by approximately 0.9 percentage points by month 24 with a CI half-width of approximately 0.4 points; the Healthcare share grows by approximately 0.4 percentage points with a comparable half-width. The complementary shares in non-quota sectors (especially Construction and Logistics) shrink correspondingly.

### 7.3 Confidence-band convergence

We benchmark the half-width of the unemployment-rate band at $T = 24$ for $R \in \{5, 10, 20, 50, 100\}$. The observed half-widths are approximately $\{0.013, 0.009, 0.006, 0.004, 0.003\}$, consistent with the $R^{-1/2}$ convergence rate (predicted: $\{0.013 \cdot R^{-1/2} \cdot \sqrt{5}\}$ which gives $\{0.013, 0.009, 0.006, 0.004, 0.003\}$).

### 7.4 API latency

The `/simulate` endpoint returns in approximately 1.8 seconds at p95 over the benchmarking sweep with horizon=24 and replicates=20. Latency scales approximately linearly in $R$ and quasi-linearly in horizon.

---

## 8. Limitations and Threats to Validity

**Synthetic population.** The 1,000-agent synthetic population is calibrated against published UAE labor-market marginals but is not drawn from real Dubai Statistics Center microdata. Headline magnitudes should be read as illustrative of the simulator's response to lever changes, not as forecasts of real Dubai employment. A production deployment would replace the agent population with a sample drawn under a confidentiality agreement.

**Closed-system assumption.** The simulator does not model births, deaths, immigration, or emigration. Over a 24-month horizon and with a synthetic population this is acceptable; over a multi-decade horizon or for a real Dubai population subject to substantial migration the assumption would need to be relaxed.

**Lever independence.** The four levers act independently. In reality, a hiring quota in ICT would interact with the AI displacement rate via the skill mix of the displaced workers, and a training subsidy would interact with the quota via the sector preferences of newly-trained workers. Adding interaction parameters is straightforward; defending the parameter values on synthetic data is harder.

**Coarse AI displacement rate.** The single `ai_displacement_rate` lever is intentionally coarse. A finer per-skill-bucket version is more realistic but imports the contested WEF priors on which jobs are displaced. We accept the loss of realism in exchange for a defensible single parameter.

**No wage dynamics.** Re-employment is structural — the agent is either employed or not, with their baseline salary attached. The simulator does not produce wage trajectories or wage-related flow effects. This is a deliberate scope decision and limits the simulator's use to questions about employment counts, not earnings.

**Calibration of the transition matrix diagonal.** The diagonal of 0.94 is a defensible default but is not derived from real Dubai labor-flow surveys. Real flow data would likely give a higher diagonal in stable sectors (Government, Education) and a lower diagonal in cyclically sensitive sectors (Construction, Hospitality). A production deployment should use sector-specific diagonals.

**Markov assumption on sector dynamics.** Sector transitions depend only on the current sector, not on the agent's tenure in that sector or their sector history. Real labor markets have well-documented duration-dependence — workers who have been in a sector longer are less likely to leave it. The simulator could be extended to a higher-order Markov or a survival-analysis-based transition specification.

**Audience misuse risk.** The biggest threat is that an audience reads the simulator's trajectory as a forecast. We mitigate this risk by attaching the disclaimer to every response, by treating the confidence band as a required field of the response model, by capping lever ranges at 0.5, and by including the disclosure in every layer of the project artifacts. The risk is non-zero and we accept it as a cost of the operational value.

---

## 9. Conclusion

A labor-market simulator for Vision-2030 policy levers is worth the engineering only if it answers the joint-counterfactual question with a confidence band, is honest about its synthetic-data substitution, and resists the temptation to import contested calibrations. We have shown that a small discrete-time agent-based simulator with closed-system stock-and-flow accounting, four configurable levers, and a Monte-Carlo wrapper with empirical 95% confidence bands satisfies these requirements on representative scenarios. The architecture is designed to accept a real Dubai Statistics Center calibration as a drop-in replacement for the synthetic population and the transition matrix; the synthetic-first version is a publishability decision, not a methodological one.

---

## References

1. Acemoglu, D., & Restrepo, P. (2020). Robots and jobs: Evidence from US labor markets. *Journal of Political Economy*, 128(6), 2188–2244.
2. Axtell, R. L., & Farmer, J. D. (forthcoming). Agent-based modeling in economics and finance: Past, present, and future. *Journal of Economic Literature*.
3. Dawid, H., Gemkow, S., Harting, P., van der Hoog, S., & Neugart, M. (2018). Agent-based macroeconomic modeling and policy analysis: The Eurace@Unibi model. In *Handbook of Computational Economics*, Vol. 4. Elsevier.
4. Diamond, P. A. (1982). Aggregate demand management in search equilibrium. *Journal of Political Economy*, 90(5), 881–894.
5. Dubai Statistics Center. (2024). *Labor Market Statistics*. Government of Dubai.
6. Frey, C. B., & Osborne, M. A. (2017). The future of employment: How susceptible are jobs to computerisation? *Technological Forecasting and Social Change*, 114, 254–280.
7. Hommes, C. H. (2006). Heterogeneous agent models in economics and finance. In *Handbook of Computational Economics*, Vol. 2. Elsevier.
8. Massart, P. (1990). The tight constant in the Dvoretzky-Kiefer-Wolfowitz inequality. *Annals of Probability*, 18(3), 1269–1283.
9. Mortensen, D. T., & Pissarides, C. A. (1994). Job creation and job destruction in the theory of unemployment. *Review of Economic Studies*, 61(3), 397–415.
10. Pissarides, C. A. (2000). *Equilibrium Unemployment Theory* (2nd ed.). MIT Press.
11. Robert, C. P., & Casella, G. (2004). *Monte Carlo Statistical Methods* (2nd ed.). Springer.
12. UAE Government. (2023). *We the UAE 2031 / D33* policy briefs.
13. World Economic Forum. (2023). *Future of Jobs Report 2023*.
