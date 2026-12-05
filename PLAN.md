# Initial plan

1. Normalize and validate the supplied history, keeping only NVDA and preserving chronological order.
2. Create leakage-safe next-session labels and a chronological holdout evaluation.
3. Train a CPU-friendly probabilistic classifier and persist model/data hashes.
4. Expose health, readiness, latest prediction, metrics, and agent-status endpoints.
5. Add offline and replay modes with idempotent prediction/evidence logs.
6. Package the service with Docker Compose and persistent evidence volumes.
7. Add pytest coverage, GitHub Actions, DVC snapshots, MLflow run metadata, and monitoring configs.
8. Verify from a clean build, record the individualized challenge response, and submit the final URL and commit SHA.
