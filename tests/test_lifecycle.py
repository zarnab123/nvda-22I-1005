from src.lifecycle import quality_gate

def test_candidate_promotes_when_quality_passes():
    assert quality_gate({"brier": 0.20})["decision"] == "PROMOTE"

def test_candidate_rejects_when_quality_fails():
    assert quality_gate({"brier": 0.40})["decision"] == "REJECT"
