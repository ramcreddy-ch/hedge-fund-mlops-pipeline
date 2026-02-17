# 8. Containerization

## What Is It?

Containerization packages your application and all its dependencies into a portable, reproducible unit (Docker image).

## Why It Matters for ML

- **Reproducibility**: Same image runs identically on laptop and production K8s cluster
- **Dependency isolation**: ML projects have many conflicting dependencies
- **CI/CD integration**: Docker images are the deployment unit

## Multi-Stage Builds

We use multi-stage Dockerfiles to minimize image size:

```dockerfile
# Stage 1: Build (install heavy deps)
FROM python:3.10-slim AS builder
COPY requirements.txt .
RUN pip install --target=/app/deps -r requirements.txt

# Stage 2: Runtime (only what's needed)
FROM python:3.10-slim
COPY --from=builder /app/deps /usr/local/lib/...
COPY src/ src/
CMD ["uvicorn", "src.serving.app:app"]
```

## Best Practices

- Use `.dockerignore` to exclude unnecessary files
- Pin base image versions for reproducibility
- Add `HEALTHCHECK` for Kubernetes integration
- Run as non-root user in production
- Use `--no-cache-dir` for pip to reduce image size

### Code Reference

See [`infrastructure/docker/`](../infrastructure/docker/)

---
*Author: Ram Chandra Chintala*
