# NVDA Market Intelligence — 22I-1005

This repository implements the NVDA next-session direction prediction service for the MLOps open-lab challenge.

## Data

The supplied multi-stock CSV is filtered to `Name == NVDA` and normalized to the six required fields: `date, open, high, low, close, volume`. The committed development snapshot is `data/nvda.csv`; it contains 1,259 chronological NVDA trading-session rows.

Implementation, tests, Compose deployment, monitoring, DVC/MLflow evidence, and replay configuration are being added incrementally.
