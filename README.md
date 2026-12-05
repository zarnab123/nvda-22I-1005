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

The Compose stack exposes the API on port 8000, Prometheus on 9090, Alertmanager on 9093, and Grafana on 3000. The CI workflow runs the test suite, trains the model, and validates the Docker image build.
