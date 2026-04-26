# Data Card — H16 Vision-2030 Labor-Market Simulator

## Dataset composition

| Layer | Source | Rows × cols | Purpose |
|-------|--------|-------------|---------|
| Synthetic agents | `src/v2030_sim/data.py::generate_agents` | 1,000 × 6 | Worker population |
| Sector transition matrix | `src/v2030_sim/data.py::build_transition_matrix` | 12 × 12 | Per-month sector flow probabilities |

## Agent fields
| Field | Type | Notes |
|-------|------|-------|
| `agent_id` | string | `AG-NNNNN` |
| `sector` | category | One of 12 sectors |
| `skill_index` | float in [0, 1] | Beta(2.5, 2.5) — humped at the middle |
| `salary_aed` | int | 4,000 – 80,000 AED, monthly |
| `employed` | int 0/1 | ~92% employed at T0 |
| `nationality_group` | category | Emirati / South Asian / Western / Other |

## Transition matrix
- Row-stochastic (12 × 12).
- Diagonal ≈ 0.94 — most workers stay sector each month.
- Off-diagonal weights biased toward strategic sectors (ICT, Healthcare, Finance, Energy, Education).

## Known biases
- Marginal sector mix is a Dubai-flavored prior, not calibrated to a specific Dubai Statistics Center release.
- Salary is a function of skill index alone, ignoring sector premia.
- Skill-bucket axis is one-dimensional; in practice we'd want at least cognitive vs manual.

## PII
None — all rows are synthetic.

## Reproducing
```bash
python -m v2030_sim.data
```
Deterministic seed = 42.

## Licensing
- Code: MIT.
- Synthetic data: MIT (this repo).
