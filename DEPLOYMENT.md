# Deployment

## Local Compose

Copy `.env.example` to `.env`, fill only private runtime values, then run:

```bash
docker compose up --build -d
docker compose ps
```

The API is on port 8000, Prometheus on 9090, Alertmanager on 9093, and Grafana on 3000.

## Versioned GHCR image

The `publish-image` workflow publishes a tagged image to GitHub Container Registry. From a clean checkout:

```bash
git tag v1.0.0
git push origin v1.0.0
```

The workflow uses the repository-provided `GITHUB_TOKEN`; no registry secret is committed. A continuously running host is required for a one-week deployment. Set `ROLL_NO`, `DATA_MODE`, `MARKET_API_URL`, `MARKET_API_TOKEN`, `SESSION_ID`, `EVIDENCE_PATH`, and `SLACK_WEBHOOK_URL` as host secrets/environment variables.

## Public API on Render

Use `render.yaml` to create a Docker Web Service from the GitHub repository. Render provides an HTTPS URL; verify `<url>/health` and `<url>/docs`. Add replay credentials and the Slack webhook only in Render's Environment settings, never in Git.
