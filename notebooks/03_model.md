# Notebook 03 — Simulator runs

## 1. Baseline run
>>> `simulate(horizon_months=24, replicates=20)` — log mean unemployment trajectory.

## 2. Training-subsidy sweep
>>> Sweep `training_subsidy` ∈ {0, 0.05, 0.10, 0.20}.
>>> Plot mean + 95% CI of unemployment trajectory per setting.

## 3. AI-displacement sweep
>>> Sweep `ai_displacement_rate` ∈ {0, 0.02, 0.05, 0.10}.
>>> Plot.

## 4. Persist
>>> `models.save_run(result, "scenario_X.joblib")`
