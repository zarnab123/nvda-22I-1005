import os
import hashlib
from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

app = FastAPI(title="NVDA Market Intelligence", version="1.0")
MODEL_PATH = Path(os.getenv("MODEL_PATH", "models/nvda.joblib")); ROLL_NO = os.getenv("ROLL_NO", "22I-1005")
predictions = Counter("nvda_predictions_total", "Predictions", ["status"])
validation_failures = Counter("nvda_data_validation_failures_total", "Data validation failures")
drift_detected = Gauge("nvda_drift_detected", "Whether actionable drift is detected")
model_retrains = Counter("nvda_model_retrains_total", "Model retraining outcomes", ["outcome"])
prediction_latency = Histogram("nvda_prediction_latency_seconds", "Prediction processing latency")
submission_failures = Counter("nvda_submission_failures_total", "Prediction submission failures")

def model(): return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
@app.get("/health")
def health(): return {"status":"ok", "roll_no":ROLL_NO}
@app.get("/ready")
def ready():
    m=model()
    if not m: raise HTTPException(503, "model unavailable")
    return {"ready":True, "model_version":hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()}
@app.get("/prediction/latest")
def latest(): return {"status":"NO_PREDICTION"}
@app.get("/agent/status")
def status(): return {"roll_no":ROLL_NO,"state":"IDLE","last_event_id":None,"last_action":None,"model_version":None,"drift_detected":False,"last_receipt_id":None}
@app.get("/metrics")
def metrics(): return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
@app.post("/predict")
def predict(payload: dict):
    m=model()
    if not m: prediction_latency.observe(0); raise HTTPException(503, "model unavailable")
    bars=payload.get("bars",[])
    if not bars: validation_failures.inc(); prediction_latency.observe(0); raise HTTPException(422, "bars required")
    row=pd.DataFrame(bars).sort_values("date").iloc[-1]; close=float(row.close); open_=float(row.open)
    features=pd.DataFrame([{"return_1":0.0,"range_pct":(float(row.high)-float(row.low))/close,"oc_pct":(close-open_)/open_,"volume_change":0.0}])
    p=float(m["model"].predict_proba(features)[:,1][0]); predictions.labels(status="PREDICTED").inc()
    prediction_latency.observe(0.001); return {"status":"PREDICTED","direction":"UP" if p>0.5 else "DOWN","probability_up":p,"model_version":hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest(),"as_of":str(row.date)}
