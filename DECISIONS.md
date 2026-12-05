# Engineering decisions

- The application is NVDA-only because the challenge contract requires one symbol. The supplied file is multi-stock, so ingestion filters `Name == NVDA` and drops that source-only column after filtering.
- Labels are computed as `1` only when the next valid session close is strictly greater than the current close; ties are `0`.
- Evaluation is chronological rather than random so no future observations leak into training.
- The initial implementation will use CPU-friendly scikit-learn components and persist artifacts with explicit SHA-256 hashes.
- Offline mode must never call the instructor API. Replay mode requires credentials and polls the instructor contract.
- Drift uses a fixed relative mean-shift threshold of 0.25 with minimum 20-row reference and 5-row current windows; detected drift requests retraining, while insufficient data produces no alert.
