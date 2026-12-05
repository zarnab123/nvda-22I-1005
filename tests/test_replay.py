from pathlib import Path
from src.replay import ReplayAgent

def test_replay_abstains_safely_without_model(tmp_path):
    agent = ReplayAgent.__new__(ReplayAgent)
    agent.roll = "22I-1005"; agent.model_path = Path(tmp_path) / "missing.joblib"
    session = {"session_id":"demo","event_id":"evt-1","as_of":"2018-02-06","next_session":"2018-02-07"}
    bars = [{"date":"2018-02-06","open":200,"high":210,"low":195,"close":205,"volume":1000}]
    payload = agent.build_prediction(session, bars)
    assert payload["status"] == "ABSTAINED"
    assert payload["reason_code"] == "MODEL_UNAVAILABLE"
    assert payload["data_sha256"]

def test_replay_payload_preserves_event_identity(tmp_path):
    agent = ReplayAgent.__new__(ReplayAgent)
    agent.roll = "22I-1005"; agent.model_path = Path(tmp_path) / "missing.joblib"
    session = {"session_id":"s1","event_id":"e7","as_of":"2020-01-01","next_session":"2020-01-02"}
    payload = agent.build_prediction(session, [{"date":"2020-01-01","open":1,"high":2,"low":1,"close":1.5,"volume":5}])
    assert payload["session_id"] == "s1" and payload["event_id"] == "e7" and payload["target_date"] == "2020-01-02"
