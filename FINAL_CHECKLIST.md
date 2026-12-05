# Final verification checklist

- [ ] GitHub repository is public and latest commit is pushed.
- [ ] `python -m pytest -q` passes.
- [ ] `python train.py` creates the model and reports accuracy/Brier score.
- [ ] `docker compose ps` shows API, Prometheus, Alertmanager, and Grafana running.
- [ ] `/health`, `/ready`, and `/metrics` respond on port 8000.
- [ ] Prometheus target is healthy on port 9090.
- [ ] Grafana dashboard is imported from `monitoring/grafana-dashboard.json`.
- [ ] Slack instructors are invited to `#nvda-22i-1005`.
- [ ] Slack webhook is private and configured only in `.env`.
- [ ] Final commit SHA and repository URL are submitted to the instructor.
