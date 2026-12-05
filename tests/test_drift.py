import pandas as pd
from src.drift import check_drift

def test_small_windows_do_not_alert():
    assert check_drift(pd.Series([1, 1, 1]), pd.Series([100, 100]))["detected"] is False

def test_shift_requests_retraining():
    result = check_drift(pd.Series([100] * 30), pd.Series([150] * 8))
    assert result["detected"] is True and result["action"] == "RETRAIN_REQUESTED"
