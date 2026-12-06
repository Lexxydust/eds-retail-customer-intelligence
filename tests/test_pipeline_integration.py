from src.pipeline import run_pipeline

def test_pipeline_loads_data(db_available):
    result = run_pipeline()
    assert result["sales"] > 0
    assert result["reviews"] > 0
    assert result["dq_checks"] >= 5
