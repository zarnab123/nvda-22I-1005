from __future__ import annotations
import json
from pathlib import Path

def quality_gate(candidate: dict, incumbent: dict | None = None, max_brier: float = 0.26) -> dict:
    """Frozen promotion rule: candidate must have a measured Brier score under threshold."""
    brier = candidate.get("brier")
    passed = brier is not None and float(brier) <= max_brier
    if incumbent and incumbent.get("brier") is not None:
        passed = passed and float(brier) <= float(incumbent["brier"]) + 0.01
    return {"passed": bool(passed), "candidate_brier": brier, "threshold": max_brier, "incumbent_brier": incumbent.get("brier") if incumbent else None, "decision": "PROMOTE" if passed else "REJECT"}

def record_lifecycle(path: str | Path, action: str, outcome: str, details: dict) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"action": action, "outcome": outcome, "details": details}, default=str) + "\n")
