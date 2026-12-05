from __future__ import annotations
from pathlib import Path
from .drift import check_drift
from .lifecycle import quality_gate, record_lifecycle
from .pipeline import train

def retrain_if_drift(reference, current, dataset="data/nvda.csv", model_path="models/candidate.joblib", evidence_path="evidence/agent_events.jsonl"):
    decision = check_drift(reference, current)
    record_lifecycle(evidence_path, "DRIFT_CHECK", "DETECTED" if decision["detected"] else "NO_ACTION", decision)
    if not decision["detected"]: return {"status":"NO_ACTION", "drift":decision}
    record_lifecycle(evidence_path, "RETRAIN_REQUESTED", "STARTED", {"trigger": decision})
    metrics = train(dataset, model_path)
    gate = quality_gate(metrics)
    record_lifecycle(evidence_path, "QUALITY_CHECK", gate["decision"], gate)
    if gate["passed"]:
        record_lifecycle(evidence_path, "PROMOTE", "PROMOTED", {"model_path": model_path, "model_sha256": metrics["model_sha256"]})
        return {"status":"PROMOTED", "drift":decision, "metrics":metrics, "gate":gate}
    record_lifecycle(evidence_path, "REJECT", "REJECTED", gate)
    return {"status":"REJECTED", "drift":decision, "metrics":metrics, "gate":gate}
