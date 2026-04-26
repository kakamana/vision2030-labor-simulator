# Feasibility Study — Vision-2030 Simulator

## 1. Data feasibility
- **Public repo:** ships only the synthetic generator (1,000 agents, 12-sector transition matrix).
- **Production path:** join Dubai Statistics Center sector marginals and (where available) labor-flow surveys to recalibrate `SECTOR_MIX` and the transition diagonal/off-diagonal split.

## 2. Technical feasibility
- **Algorithmic shortlist**
  - Discrete-time agent-based simulator (this repo)
  - Stock-and-flow ODE variant (potential extension if scale demands it)
  - Hybrid micro-macro (out of scope for v0.1)
- **Compute:** 24 months × 30 replicates × 1,000 agents runs in ~2-3 seconds on 1 CPU.
- **Serving:** FastAPI; no model artifact required (generator is fast enough to run live).

## 3. Economic feasibility
| Line item | Monthly cost |
|-----------|--------------|
| 1× small container | ~$8 |
| **Total** | **~$8 / mo** |

## 4. Operational feasibility
- **Refresh cadence:** annual recalibration to public Dubai labor-market data.
- **Monitoring:** lever-monotonicity + CI-shrinkage smoke tests in CI.

## 5. Ethical / legal feasibility
- No PII; agent populations are synthetic.
- Outputs are scenario-illustrations, not forecasts — disclaimer on every response.
- Lever-tuning UI does not enable any real-world labor-market action; it is descriptive only.

## 6. Recommendation
**Go.** Cheap, defensible, and the lever-by-lever framing makes for great policy storytelling.
