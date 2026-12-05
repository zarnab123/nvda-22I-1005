"""Small authenticated replay client; offline mode never imports or calls it."""
from __future__ import annotations
import json, os, time
from pathlib import Path
import requests
from .pipeline import canonical_hash

class ReplayAgent:
    def __init__(self):
        self.base = os.environ["MARKET_API_URL"].rstrip("/")
        self.token = os.environ["MARKET_API_TOKEN"]
        self.roll = os.environ["ROLL_NO"]
        self.session_id = os.environ["SESSION_ID"]
        self.evidence = Path(os.getenv("EVIDENCE_PATH", "evidence")); self.evidence.mkdir(parents=True, exist_ok=True)
        self.pending = self.evidence / "pending_predictions.json"

    def get(self, path, **kwargs):
        return requests.get(self.base + path, headers={"Authorization": f"Bearer {self.token}"}, timeout=15, **kwargs)

    def build_prediction(self, session, bars, model_version="offline-model"):
        latest = bars[-1]
        return {"schema_version":"1.0","roll_no":self.roll,"session_id":session["session_id"],"event_id":session["event_id"],"symbol":"NVDA","as_of":session["as_of"],"target_date":session["next_session"],"status":"ABSTAINED","direction":None,"probability_up":None,"model_version":model_version,"model_sha256":None,"trained_through":latest["date"],"data_sha256":canonical_hash(bars),"drift_detected":False,"reason_code":"MODEL_UNAVAILABLE"}

    def save_pending(self, payload):
        self.pending.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")

    def run_once(self):
        session = self.get("/v1/session").json()
        if session.get("phase") != "OPEN" or not session.get("event_id"): return "WAITING"
        bars_response = self.get("/v1/bars", params={"limit": int(os.getenv("BARS_LIMIT", "750"))}).json()
        if bars_response.get("event_id") != session.get("event_id"): return "MISMATCH_RETRY"
        payload = self.build_prediction(session, bars_response["bars"])
        self.save_pending(payload)
        response = requests.post(self.base + "/v1/predictions", headers={"Authorization": f"Bearer {self.token}", "Content-Type":"application/json"}, json=payload, timeout=15)
        (self.evidence / "predictions.jsonl").open("a", encoding="utf-8").write(json.dumps({"payload":payload,"http_status":response.status_code,"receipt":response.json()})+"\n")
        return response.status_code

    def loop(self):
        while True:
            self.run_once(); time.sleep(int(os.getenv("POLL_SECONDS", "5")))
