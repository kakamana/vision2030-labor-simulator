"""Discrete-time agent-based simulator with Monte-Carlo wrapper."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .data import SECTORS, build_transition_matrix, generate_agents
from .features import PolicyParams

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
DATA_PROC = Path(__file__).resolve().parents[2] / "data" / "processed"


@dataclass
class SimulationResult:
    horizon_months: int
    replicates: int
    sector_employment_trajectory: np.ndarray  # shape (replicates, horizon, n_sectors)
    unemployment_rate: np.ndarray             # shape (replicates, horizon)
    policy: PolicyParams


def _step(
    state_sector: np.ndarray,
    state_employed: np.ndarray,
    P: np.ndarray,
    policy: PolicyParams,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply one month's transitions to the agent population in-place semantics."""
    n = state_sector.shape[0]
    new_sector = state_sector.copy()
    new_employed = state_employed.copy()

    # 1. Employed agents may move sector per the transition matrix
    for i in range(n):
        if state_employed[i] == 1:
            row = P[state_sector[i]]
            new_sector[i] = rng.choice(len(SECTORS), p=row)

    # 2. AI displacement — chance to flip employed -> unemployed
    if policy.ai_displacement_rate > 0:
        flip = rng.random(n) < policy.ai_displacement_rate
        new_employed[(state_employed == 1) & flip] = 0

    # 3. Baseline separations
    flip = rng.random(n) < policy.baseline_separation
    new_employed[(new_employed == 1) & flip] = 0

    # 4. Re-employment (subsidy bumps the prob, capped at 0.99)
    p_re = min(0.99, policy.baseline_reemploy + policy.training_subsidy)
    flip = rng.random(n) < p_re
    became_employed = (new_employed == 0) & flip
    new_employed[became_employed] = 1

    # 5. Hiring quotas — a fraction of newly-employed are routed into ICT / Healthcare
    if became_employed.any():
        quota_total = policy.hiring_quota_ict + policy.hiring_quota_health
        if quota_total > 0:
            ict_idx = SECTORS.index("ICT")
            health_idx = SECTORS.index("Healthcare")
            hires = np.where(became_employed)[0]
            mask_q = rng.random(hires.shape[0]) < quota_total
            ict_share = (
                policy.hiring_quota_ict / quota_total if quota_total > 0 else 0.0
            )
            for h, take in zip(hires, mask_q):
                if take:
                    new_sector[h] = ict_idx if rng.random() < ict_share else health_idx

    return new_sector, new_employed


def simulate_once(
    agents: pd.DataFrame,
    P: pd.DataFrame,
    horizon_months: int,
    policy: PolicyParams,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    """Run one replicate; return (sector_emp[horizon, n_sectors], unemp_rate[horizon])."""
    rng = np.random.default_rng(seed)
    sector_idx = np.array([SECTORS.index(s) for s in agents["sector"].values], dtype=np.int64)
    employed = agents["employed"].values.copy().astype(np.int8)
    P_arr = P.loc[SECTORS, SECTORS].to_numpy()

    sector_emp = np.zeros((horizon_months, len(SECTORS)), dtype=np.int64)
    unemp = np.zeros(horizon_months, dtype=np.float64)
    n = len(agents)

    for t in range(horizon_months):
        sector_idx, employed = _step(sector_idx, employed, P_arr, policy, rng)
        for j, _ in enumerate(SECTORS):
            sector_emp[t, j] = int(((sector_idx == j) & (employed == 1)).sum())
        unemp[t] = float((employed == 0).sum() / n)
    return sector_emp, unemp


def simulate(
    horizon_months: int = 24,
    replicates: int = 30,
    policy: PolicyParams | None = None,
    agents: pd.DataFrame | None = None,
    P: pd.DataFrame | None = None,
    seed: int = 7,
) -> SimulationResult:
    """Monte-Carlo wrapper — runs `replicates` independent simulations."""
    policy = policy or PolicyParams()
    agents = agents if agents is not None else generate_agents()
    P = P if P is not None else build_transition_matrix()

    traj = np.zeros((replicates, horizon_months, len(SECTORS)), dtype=np.int64)
    unemp = np.zeros((replicates, horizon_months), dtype=np.float64)
    for r in range(replicates):
        s_emp, u = simulate_once(agents, P, horizon_months, policy, seed=seed + r)
        traj[r] = s_emp
        unemp[r] = u
    return SimulationResult(
        horizon_months=horizon_months,
        replicates=replicates,
        sector_employment_trajectory=traj,
        unemployment_rate=unemp,
        policy=policy,
    )


def save_run(result: SimulationResult, name: str = "last_run.joblib") -> Path:
    path = MODEL_DIR / name
    joblib.dump(result, path)
    return path


def main() -> None:
    agents_path = DATA_PROC / "agents.parquet"
    if not agents_path.exists():
        from .data import make_dataset

        make_dataset()
    agents = pd.read_parquet(agents_path)
    P = pd.read_parquet(DATA_PROC / "transition_matrix.parquet")
    res = simulate(horizon_months=24, replicates=20, agents=agents, P=P)
    out = save_run(res)
    mean_unemp = res.unemployment_rate.mean(axis=0)
    print(
        f"saved Monte-Carlo run -> {out} ; "
        f"mean unemployment T0={mean_unemp[0]:.3f} -> T_end={mean_unemp[-1]:.3f}"
    )


if __name__ == "__main__":
    main()
