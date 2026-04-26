# Business Requirements — Dubai Vision-2030 Labor-Market Simulator

## 1. Problem Statement
Vision 2030 / D33 will commit billions of AED across training subsidies, sector hiring quotas, and AI-displacement counter-programs. Strategy teams need a stress-test environment where they can pull each lever in isolation and see the resulting employment trajectories with confidence intervals — *before* the budget is signed.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| Chief Strategy Officer | Lever-by-lever scenario analysis | Sliders + sector chart + 95% CI bands |
| Chief People Officer | Workforce planning under shocks | Unemployment trajectory under AI-displacement scenarios |
| Public-policy advisor | Defensible "what-if" narrative | Methodology doc with full equations |
| Data Science | Reusable agent-based core | `simulate_once` reusable in other labor-market projects |

## 3. Business Objectives
1. Quantify sector-level employment trajectories under any combination of Vision-2030 levers.
2. Always return CI bands — never point estimates.
3. Sub-second simulation for typical scenarios (24 months × 20 replicates).
4. Calibratable to Dubai Statistics Center marginals.

## 4. KPIs
| KPI | Target |
|-----|--------|
| Lever-response monotonicity | training_subsidy ↑ ⇒ unemployment ↓ |
| CI shrinks as `replicates` grows | empirical (sanity test in CI) |
| API p95 latency for default scenario | < 1 s |

## 5. Scope
**In:** four levers (training subsidy, two hiring quotas, AI displacement); 12 sectors; horizons up to 120 months.
**Out:** wage dynamics, immigration policy, demographic transitions, geographic mobility within UAE.

## 6. Constraints & Assumptions
- Synthetic populations only in the public repo.
- "AI displacement rate" is a coarse single number — production version would split by skill bucket.
- Simulator outputs are scenario-illustrations, not forecasts. The disclaimer is on every API response.

## 7. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Audience reads outputs as forecasts | High | High | Disclaimer on every API response and in the UI |
| Calibration drift away from real Dubai marginals | Medium | Medium | Annual recalibration against Dubai Statistics Center data |
| Hidden assumption in the transition matrix | Medium | High | Methodology doc explicitly lists every prior |
