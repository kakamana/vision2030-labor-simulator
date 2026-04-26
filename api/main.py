"""FastAPI for the Dubai Vision-2030 Labor-Market Simulator.

Endpoints:
    GET  /health
    POST /simulate   - run a Monte-Carlo scenario (returns mean + 95% CI per sector)
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from v2030_sim.serve import run_scenario

app = FastAPI(title="Vision-2030 Labor-Market Simulator", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DISCLAIMER = (
    "Simulation outputs are scenario-illustrations, not forecasts. "
    "Calibrate to Dubai Statistics Center marginals before policy use."
)


class ScenarioRequest(BaseModel):
    horizon_months: int = Field(24, ge=1, le=120)
    replicates: int = Field(20, ge=1, le=200)
    training_subsidy: float = Field(0.0, ge=0.0, le=0.5)
    hiring_quota_ict: float = Field(0.0, ge=0.0, le=0.5)
    hiring_quota_health: float = Field(0.0, ge=0.0, le=0.5)
    ai_displacement_rate: float = Field(0.0, ge=0.0, le=0.5)


class SectorTrajectory(BaseModel):
    sector: str
    mean: list[float]
    lower: list[float]
    upper: list[float]


class UnemploymentBlock(BaseModel):
    mean: list[float]
    lower: list[float]
    upper: list[float]


class ScenarioResponse(BaseModel):
    horizon_months: int
    replicates: int
    sector_employment_trajectory: list[SectorTrajectory]
    unemployment_rate: UnemploymentBlock
    ci: dict
    policy: dict
    disclaimer: str = DISCLAIMER


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/simulate", response_model=ScenarioResponse)
def simulate_endpoint(req: ScenarioRequest) -> ScenarioResponse:
    try:
        out = run_scenario(
            horizon_months=req.horizon_months,
            replicates=req.replicates,
            training_subsidy=req.training_subsidy,
            hiring_quota_ict=req.hiring_quota_ict,
            hiring_quota_health=req.hiring_quota_health,
            ai_displacement_rate=req.ai_displacement_rate,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))
    return ScenarioResponse(**out)
