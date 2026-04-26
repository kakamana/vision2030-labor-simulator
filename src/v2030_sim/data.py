"""Synthetic agent population + sector transition matrix for the V2030 simulator.

Outputs:
    data/processed/agents.parquet         — 1,000 worker agents
    data/processed/transition_matrix.parquet — 12×12 sector transition probs

The transition matrix favors staying put (high diagonal), with small flows
biased toward strategic sectors (ICT, Healthcare, Finance, Renewable Energy)
in line with Vision 2030 priorities.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
RAW = DATA_DIR / "raw"
PROCESSED = DATA_DIR / "processed"

SECTORS = [
    "ICT", "Finance", "Healthcare", "Government", "Hospitality",
    "Construction", "Energy", "Retail", "Education", "Logistics",
    "Real Estate", "Media",
]
N_SECTORS = len(SECTORS)
N_AGENTS_DEFAULT = 1_000

NATIONALITY_GROUPS = ["Emirati", "South Asian", "Western", "Other"]
NATIONALITY_P = [0.12, 0.55, 0.15, 0.18]

# Marginal sector mix (loose Dubai-flavored prior; reproducibility seed = 42)
SECTOR_MIX = np.array([0.08, 0.10, 0.07, 0.09, 0.13, 0.12, 0.05,
                       0.10, 0.06, 0.08, 0.07, 0.05])
SECTOR_MIX = SECTOR_MIX / SECTOR_MIX.sum()

STRATEGIC_BIAS = {
    "ICT": 0.020, "Healthcare": 0.012, "Finance": 0.010,
    "Energy": 0.008, "Education": 0.006,
}


def generate_agents(n: int = N_AGENTS_DEFAULT, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    sectors = rng.choice(SECTORS, size=n, p=SECTOR_MIX)
    nationality = rng.choice(NATIONALITY_GROUPS, size=n, p=NATIONALITY_P)
    skill_index = rng.beta(2.5, 2.5, size=n)  # 0..1
    employed = rng.binomial(1, 0.92, size=n)  # ~8% baseline unemployment
    salary_aed = (8_000 + skill_index * 24_000 + rng.normal(0, 1_500, size=n)).round(-2)
    salary_aed = np.clip(salary_aed, 4_000, 80_000)

    df = pd.DataFrame(
        dict(
            agent_id=[f"AG-{i:05d}" for i in range(1, n + 1)],
            sector=sectors,
            skill_index=skill_index,
            salary_aed=salary_aed,
            employed=employed,
            nationality_group=nationality,
        )
    )
    return df


def build_transition_matrix(seed: int = 42) -> pd.DataFrame:
    """Build a 12×12 row-stochastic sector transition matrix per month.

    High diagonal (~0.94) — most workers stay put each month.
    Off-diagonals weighted by SECTOR_MIX and STRATEGIC_BIAS.
    """
    rng = np.random.default_rng(seed)
    P = np.zeros((N_SECTORS, N_SECTORS))
    for i, src in enumerate(SECTORS):
        diag = 0.94
        off = 1.0 - diag
        weights = SECTOR_MIX.copy()
        # boost flows into strategic sectors
        for sec, bonus in STRATEGIC_BIAS.items():
            j = SECTORS.index(sec)
            weights[j] += bonus
        # zero out the self-flow (already accounted for by diagonal)
        weights[i] = 0.0
        weights = weights / weights.sum()
        # tiny uniform noise to keep things non-degenerate
        weights = weights + rng.normal(0, 0.001, size=N_SECTORS)
        weights = np.clip(weights, 1e-5, None)
        weights[i] = 0.0
        weights = weights / weights.sum()
        P[i] = off * weights
        P[i, i] = diag
        P[i] = P[i] / P[i].sum()
    return pd.DataFrame(P, index=SECTORS, columns=SECTORS)


def make_dataset() -> tuple[pd.DataFrame, pd.DataFrame]:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    agents = generate_agents()
    P = build_transition_matrix()
    agents.to_parquet(PROCESSED / "agents.parquet", index=False)
    P.to_parquet(PROCESSED / "transition_matrix.parquet")
    return agents, P


if __name__ == "__main__":
    agents, P = make_dataset()
    print(
        f"wrote {len(agents):,} agents -> data/processed/agents.parquet ; "
        f"{P.shape[0]}×{P.shape[1]} transition matrix -> transition_matrix.parquet"
    )
