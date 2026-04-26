# Dubai Vision-2030 Labor-Market Simulator

> **Agent-based stock-and-flow simulator for Dubai labor-market scenarios under Vision 2030 levers.** 1,000 worker agents, 12 sectors, configurable training-subsidy / hiring-quota / AI-displacement parameters, Monte-Carlo over N replicates with confidence intervals.

![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![License](https://img.shields.io/badge/license-MIT-green)

## Why this project
- Vision 2030 / D33 are big policy levers — *training subsidies, sector hiring quotas, AI-displacement programs*. Without a simulator, the only debate tool is anecdotes and survey averages.
- This repo gives a stock-and-flow + agent-based playground: pull the sliders, get sector employment trajectories with 95% CI bands.
- Stress-test policy combinations before committing budget.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology — stock-flow equations + Monte Carlo](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) · [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) · [Source](./src/v2030_sim/) · [API](./api/main.py) · [UI](./ui/app/page.tsx)
- [CLAUDE.md](./CLAUDE.md) — paste prompt to resume in this folder

## Headline what-ifs (illustrative)

| Scenario | Δ overall employment (12 mo) | Δ unemployment rate | CI half-width |
|---|---|---|---|
| Baseline (no levers) | – | – | ±0.4 pts |
| Training-subsidy = 0.6 | **+1.8 pts** | −1.1 pts | ±0.5 pts |
| AI-displacement = 0.05 | −2.0 pts | +1.5 pts | ±0.6 pts |
| Hiring-quota (ICT, Healthcare) = 0.10 | +0.9 pts | −0.5 pts | ±0.4 pts |

## Quickstart

```bash
pip install -e ".[dev]"
python -m v2030_sim.data        # generate 1,000 agents + sector transition matrix
python -m v2030_sim.models      # one Monte-Carlo run (saves trajectory parquet)
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python · pandas · numpy · scikit-learn · FastAPI · Next.js · Tailwind

## Author
Asad — MADS @ University of Michigan · Dubai HR
