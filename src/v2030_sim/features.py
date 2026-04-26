"""Helpers shared between the simulator and the API."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PolicyParams:
    """Vision-2030 lever bundle.

    Attributes:
        training_subsidy: prob bonus that an unemployed agent re-employs each step.
        hiring_quota_ict: extra inflow probability into ICT.
        hiring_quota_health: extra inflow probability into Healthcare.
        ai_displacement_rate: per-step prob an agent is displaced into unemployment.
        baseline_reemploy: baseline per-step prob unemployed -> employed.
        baseline_separation: baseline per-step prob employed -> unemployed.
    """

    training_subsidy: float = 0.0
    hiring_quota_ict: float = 0.0
    hiring_quota_health: float = 0.0
    ai_displacement_rate: float = 0.0
    baseline_reemploy: float = 0.06
    baseline_separation: float = 0.015
