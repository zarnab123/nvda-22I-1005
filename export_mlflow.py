import json
from pathlib import Path
import mlflow

if __name__ == "__main__":
    runs = mlflow.search_runs(order_by=["start_time DESC"], max_results=1)
    if runs.empty: raise SystemExit("No MLflow run found")
    row = runs.iloc[0]
    summary = {"run_id": row.run_id, "experiment_id": str(row.experiment_id), "status": row.status, "metrics": {"accuracy": float(row["metrics.accuracy"]), "brier": float(row["metrics.brier"])}, "params": {"dataset": row["params.dataset"], "features": row["params.features"], "split": row["params.split"]}, "artifact_uri": row.artifact_uri}
    Path("evidence/mlflow_run.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
