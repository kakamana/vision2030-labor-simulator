# Evaluation Plan — Vision-2030 Simulator

## 1. Sanity scorecard

| Property | Test |
|----------|------|
| Lever monotonicity | training_subsidy ↑ ⇒ steady-state unemployment ↓ |
| Lever monotonicity | ai_displacement_rate ↑ ⇒ unemployment ↑ |
| Quota effect | hiring_quota_ict ↑ ⇒ ICT employment share ↑ |
| CI shrinkage | replicates ↑ ⇒ CI half-width ↓ (rate ≈ R⁻½) |
| Marginal preservation (no levers) | sector marginals at T_end ≈ T_0 |

All five tests are smoke-tested in CI.

## 2. Steady-state behavior

- Run with all levers = 0 for 120 months, 50 replicates.
- Confirm that unemployment rate converges to a stable band (no runaway).
- Document the steady-state band in `notebooks/04_eval.md`.

## 3. Lever sweeps

For each lever:
- Sweep the lever in 0.05 steps; hold others at 0.
- Report Δ(end-of-horizon unemployment) vs lever value with 95% CI bands.

## 4. Combination grid

- 3-lever orthogonal grid (training_subsidy ∈ {0, 0.10, 0.20} × ai_displacement ∈ {0, 0.02, 0.05} × quota_ict ∈ {0, 0.10}).
- Heat-map of end-of-horizon unemployment.

## 5. Robustness

- Re-run with 500 agents vs 2,000 — confirm the qualitative results don't move.
- Re-fit the transition matrix with diagonal ∈ {0.90, 0.94, 0.97} — confirm rankings.

## 6. Deployment readiness checklist
- [ ] Sanity scorecard all green
- [ ] `/simulate` p95 < 1 s for default scenario
- [ ] Disclaimer present on every API response and in the UI
- [ ] Methodology doc covers every lever and the Monte-Carlo CI
