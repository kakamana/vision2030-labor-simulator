# Model Card — Vision-2030 Labor-Market Simulator

## Intended use
Lever-tuning scenario analysis under Vision-2030 priorities. **Decision-support only**, not a forecast or a basis for any individual employment decision.

## Inputs
- 1,000 synthetic agents (see `data/data_card.md`)
- 12 × 12 sector transition matrix
- Four lever knobs: training subsidy, hiring quota ICT, hiring quota Healthcare, AI displacement

## Outputs
- Per-sector mean employment trajectory + empirical 95% CI
- Overall unemployment rate trajectory + empirical 95% CI

## Family
- Discrete-time agent-based simulator (Markov chain on sectors + Bernoulli flow events)
- Monte-Carlo wrapper for empirical CIs

## Sanity tests (in CI)
- Lever monotonicity (training subsidy ↓ unemployment, AI displacement ↑ unemployment)
- CI shrinkage as replicates grow

## Limitations
- Closed population (no immigration / emigration in v0.1)
- One-dimensional skill index
- Calibration uses Dubai-flavored priors only — not anchored to a specific data release

## Ethical considerations
- Outputs are scenario-illustrations, not forecasts
- Disclaimer present on every API response and in the UI
- The simulator is descriptive of synthetic agents — it never targets a real worker

## Retraining / recalibration
- Annual cadence, against the latest Dubai Statistics Center sector marginals
