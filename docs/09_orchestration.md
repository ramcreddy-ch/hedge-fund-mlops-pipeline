# 9. Orchestration (Kubernetes)

## What Is It?

Kubernetes (K8s) orchestrates containerized applications across a cluster, handling scaling, self-healing, and deployment strategies.

## Key K8s Resources for ML

| Resource | Purpose |
|----------|---------|
| **Deployment** | Run N replicas of model server |
| **Service** | Stable network endpoint for pods |
| **HPA** | Auto-scale based on CPU or custom metrics |
| **ConfigMap** | Model configuration (non-secret) |
| **Secret** | API keys, database passwords |

## Auto-Scaling with Custom Metrics

We scale based on both CPU utilization AND prediction latency:

```yaml
metrics:
  - type: Resource
    resource:
      name: cpu
      target: 70%
  - type: Pods
    pods:
      metric: prediction_latency_seconds
      target: 50ms
```

## Deployment Strategies in K8s

### Canary Deployment (What We Use)

1. Deploy new model to 1 pod (10% traffic via Istio/nginx weight)
2. Monitor error rate and latency for 30 minutes
3. If green, promote to all pods
4. If red, rollback instantly

### Code Reference

See [`infrastructure/k8s/`](../infrastructure/k8s/)

---
*Author: Ram Chandra Chintala*
