import pandas as pd
from src.retrain import retrain_if_drift

def test_drift_retraining_is_recorded(tmp_path):
    events = tmp_path / "events.jsonl"; model = tmp_path / "candidate.joblib"
    result = retrain_if_drift(pd.Series([100] * 30), pd.Series([150] * 8), "data/nvda.csv", model, events)
    assert result["status"] in ("PROMOTED", "REJECTED")
    text = events.read_text(encoding="utf-8")
    assert "DRIFT_CHECK" in text and "RETRAIN_REQUESTED" in text and "QUALITY_CHECK" in text
