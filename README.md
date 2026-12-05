# NVDA Market Intelligence — 22I-1005

This repository implements the NVDA next-session direction prediction service for the MLOps open-lab challenge.

## Data

The supplied multi-stock CSV is filtered to `Name == NVDA` and normalized to the six required fields: `date, open, high, low, close, volume`. The committed development snapshot is `data/nvda.csv`; it contains 1,259 chronological NVDA trading-session rows.

Implementation, tests, Compose deployment, monitoring, DVC/MLflow evidence, and replay configuration are being added incrementally.

## Local commands

```bash
python -m pip install -r requirements.txt
python train.py
pytest -q
uvicorn src.main:app --reload
```

Offline development uses `DATA_MODE=offline` and never calls the instructor API. Replay requires `MARKET_API_URL`, `MARKET_API_TOKEN`, and `SESSION_ID` in a private `.env` file.

## Slack and monitoring

The class Slack channel is used for operational alert evidence, not for the prediction API itself. Configure the private `SLACK_WEBHOOK_URL` at runtime; never commit the webhook. Prometheus loads `monitoring/alerts.yml`, and Alertmanager uses `monitoring/alertmanager.yml.example` to route data-quality and drift alerts to the project Slack channel.

Offline Compose uses a null Alertmanager receiver so it can start without a webhook. For the replay/deployment environment, use the Slack-enabled example configuration and set the private webhook secret.

The Compose stack exposes the API on port 8000, Prometheus on 9090, Alertmanager on 9093, and Grafana on 3000. The CI workflow runs the test suite, trains the model, and validates the Docker image build.

## Architecture and evidence

`src/pipeline.py` validates the NVDA OHLCV snapshot, creates next-session labels without leakage, trains a probabilistic classifier, and writes `evidence/model_manifest.json`. `src/main.py` exposes the local REST API and Prometheus metrics. `src/replay.py` polls the instructor contract in replay mode, preserves pending payloads, and records `predictions.jsonl` and `agent_events.jsonl`. `src/drift.py` and `src/lifecycle.py` define the fixed drift and promotion policies.

Evidence locations: `data/snapshots/` contains initial and changed DVC snapshots; `evidence/` contains model lineage and runtime logs; `monitoring/` contains Prometheus, Alertmanager, and Grafana configuration; `FINAL_CHECKLIST.md` contains the final verification steps.

## Limitations

The development CSV is historical NVDA data and cannot prove future predictive skill. Instructor replay credentials and session identifiers are intentionally supplied later and must remain private. A continuously running public host is required for a one-week live deployment; local Compose is the reproducible development deployment.
