# Infrastructure (local stack)

## Compose file

From the **repository root**:

```bash
docker compose -f infrastructure/docker-compose.yaml up -d
```

Services: MLflow, OPA, Prometheus, Grafana.

## Paths

- **Prometheus:** configuration is in `prometheus/prometheus.yml` (relative to this directory). The compose file bind-mounts `./prometheus` to `/etc/prometheus` inside the container.
- **OPA:** expects Rego files under `../policies` (the repo `policies/` folder). See `policies/README.md`.

## MLflow artifacts

The compose file bind-mounts `./mlflow-artifacts` (next to this `docker-compose.yaml`) into the container. The directory is tracked via `.gitkeep` so the mount path exists on clone.
