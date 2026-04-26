from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_simulate_endpoint():
    body = dict(
        horizon_months=6,
        replicates=3,
        training_subsidy=0.05,
        hiring_quota_ict=0.05,
        hiring_quota_health=0.05,
        ai_displacement_rate=0.01,
    )
    r = client.post("/simulate", json=body)
    assert r.status_code == 200
    out = r.json()
    assert out["horizon_months"] == 6
    assert out["replicates"] == 3
    assert len(out["sector_employment_trajectory"]) == 12
    assert "unemployment_rate" in out
    assert "disclaimer" in out


def test_data_generator_shape():
    from v2030_sim.data import generate_agents, build_transition_matrix

    agents = generate_agents(n=200, seed=11)
    assert len(agents) == 200
    assert {"agent_id", "sector", "skill_index", "salary_aed", "employed"}.issubset(
        agents.columns
    )
    P = build_transition_matrix(seed=11)
    assert P.shape == (12, 12)
    # rows sum to ~1
    rs = P.sum(axis=1)
    assert ((rs - 1.0).abs() < 1e-6).all()


def test_monte_carlo_ci_shrinks():
    """More replicates => narrower CI on overall unemployment."""
    from v2030_sim.serve import run_scenario

    a = run_scenario(6, 3, 0, 0, 0, 0)
    b = run_scenario(6, 30, 0, 0, 0, 0)
    width_a = a["unemployment_rate"]["upper"][-1] - a["unemployment_rate"]["lower"][-1]
    width_b = b["unemployment_rate"]["upper"][-1] - b["unemployment_rate"]["lower"][-1]
    # Not strictly monotone for tiny replicates, but should hold most of the time.
    assert width_b <= width_a + 0.05
