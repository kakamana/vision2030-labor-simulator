"""Wrap the Monte-Carlo simulator into a JSON-friendly response for the API."""
from __future__ import annotations

import numpy as np

from .data import SECTORS
from .features import PolicyParams
from .models import simulate


def run_scenario(
    horizon_months: int,
    replicates: int,
    training_subsidy: float,
    hiring_quota_ict: float,
    hiring_quota_health: float,
    ai_displacement_rate: float,
) -> dict:
    """Run a Monte-Carlo simulation and return mean / CI per sector and overall."""
    policy = PolicyParams(
        training_subsidy=training_subsidy,
        hiring_quota_ict=hiring_quota_ict,
        hiring_quota_health=hiring_quota_health,
        ai_displacement_rate=ai_displacement_rate,
    )
    res = simulate(
        horizon_months=horizon_months, replicates=replicates, policy=policy
    )
    traj = res.sector_employment_trajectory  # (R, H, S)
    mean_traj = traj.mean(axis=0)
    lo_traj = np.percentile(traj, 2.5, axis=0)
    hi_traj = np.percentile(traj, 97.5, axis=0)
    unemp = res.unemployment_rate
    sectors_block = []
    for j, name in enumerate(SECTORS):
        sectors_block.append(
            dict(
                sector=name,
                mean=mean_traj[:, j].tolist(),
                lower=lo_traj[:, j].tolist(),
                upper=hi_traj[:, j].tolist(),
            )
        )
    return dict(
        horizon_months=res.horizon_months,
        replicates=res.replicates,
        sector_employment_trajectory=sectors_block,
        unemployment_rate=dict(
            mean=unemp.mean(axis=0).tolist(),
            lower=np.percentile(unemp, 2.5, axis=0).tolist(),
            upper=np.percentile(unemp, 97.5, axis=0).tolist(),
        ),
        ci=dict(method="empirical_2.5_97.5"),
        policy=dict(
            training_subsidy=training_subsidy,
            hiring_quota_ict=hiring_quota_ict,
            hiring_quota_health=hiring_quota_health,
            ai_displacement_rate=ai_displacement_rate,
        ),
    )
