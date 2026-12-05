"""Deterministic, explainable drift policy."""
import pandas as pd

def check_drift(reference: pd.Series, current: pd.Series, threshold: float = 0.25) -> dict:
    ref = pd.to_numeric(reference, errors="coerce").dropna(); cur = pd.to_numeric(current, errors="coerce").dropna()
    if len(ref) < 20 or len(cur) < 5: statistic = 0.0
    else: statistic = float(abs(cur.mean()-ref.mean()) / max(abs(ref.mean()), 1e-9))
    detected = statistic > threshold
    return {"detected": detected, "statistic": statistic, "threshold": threshold, "reference_window": len(ref), "current_window": len(cur), "action": "RETRAIN_REQUESTED" if detected else "NO_ACTION"}
