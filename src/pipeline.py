from pathlib import Path
import hashlib, json
import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

REQUIRED = ["date", "open", "high", "low", "close", "volume"]
FEATURES = ["return_1", "range_pct", "oc_pct", "volume_change"]

def load_nvda(path):
    df = pd.read_csv(path)
    if "Name" in df.columns: df = df[df.Name == "NVDA"].copy()
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError(f"Missing required columns: {missing}")
    df = df[REQUIRED].copy(); df.date = pd.to_datetime(df.date, errors="coerce")
    for c in REQUIRED[1:]: df[c] = pd.to_numeric(df[c], errors="coerce")
    if df.date.isna().any() or df.date.duplicated().any(): raise ValueError("Invalid or duplicate dates")
    df = df.sort_values("date").reset_index(drop=True)
    if (df[["open","high","low","close"]] <= 0).any().any(): raise ValueError("Prices must be positive")
    if (df.volume < 0).any() or (df.volume % 1 != 0).any(): raise ValueError("Volume must be a nonnegative integer")
    if (df.low > df[["open","close","high"]].min(axis=1)).any(): raise ValueError("Invalid low")
    if (df.high < df[["open","close","low"]].max(axis=1)).any(): raise ValueError("Invalid high")
    return df

def make_training_frame(df):
    out = df.copy(); out["return_1"] = out.close.pct_change().fillna(0.0); out["range_pct"] = (out.high-out.low)/out.close
    out["oc_pct"] = (out.close-out.open)/out.open; out["volume_change"] = out.volume.replace(0, pd.NA).pct_change().fillna(0)
    out["target"] = (out.close.shift(-1) > out.close).astype(int)
    return out.iloc[:-1].dropna(subset=FEATURES).reset_index(drop=True)

def train(dataset, model_path):
    df = load_nvda(dataset); frame = make_training_frame(df); split = int(len(frame)*.8)
    model = Pipeline([("scale", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, random_state=42))])
    model.fit(frame[FEATURES].iloc[:split], frame.target.iloc[:split]); x = frame[FEATURES].iloc[split:]; y = frame.target.iloc[split:]
    p = model.predict_proba(x)[:,1]; metrics = {"accuracy": float(accuracy_score(y, model.predict(x))), "brier": float(brier_score_loss(y,p)), "rows": len(df), "training_cutoff": str(df.date.iloc[split-1].date())}
    path = Path(model_path); path.parent.mkdir(parents=True, exist_ok=True); joblib.dump({"model":model,"features":FEATURES,"metrics":metrics}, path)
    metrics["model_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    joblib.dump({"model": model, "features": FEATURES, "metrics": metrics}, path)
    manifest = {"model_path": str(path), "model_version": metrics["model_sha256"], "model_sha256": metrics["model_sha256"], "dataset_path": str(dataset), "training_cutoff": metrics["training_cutoff"], "rows": metrics["rows"], "accuracy": metrics["accuracy"], "brier": metrics["brier"]}
    manifest_path = Path("evidence/model_manifest.json"); manifest_path.parent.mkdir(parents=True, exist_ok=True); manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    try:
        import mlflow
        with mlflow.start_run(run_name="nvda-training"):
            mlflow.log_params({"dataset": str(dataset), "features": ",".join(FEATURES), "split": split})
            mlflow.log_metrics({"accuracy": metrics["accuracy"], "brier": metrics["brier"]})
            mlflow.log_artifact(str(path), artifact_path="model")
    except ImportError:
        pass
    return metrics

def canonical_hash(records):
    raw = json.dumps(sorted(records, key=lambda x:x.get("date","")), sort_keys=True, separators=(",",":"), ensure_ascii=False, allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()
