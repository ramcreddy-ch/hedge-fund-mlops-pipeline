# 12. Infrastructure as Code (IaC)

## What Is It?

IaC manages cloud infrastructure through declarative configuration files instead of manual console clicks. Every resource is version-controlled and reproducible.

## Our Stack: Terraform

### Resources Provisioned

| Resource | Service | Purpose |
|----------|---------|---------|
| **EKS Cluster** | AWS EKS | Run model serving pods |
| **VPC** | AWS VPC | Network isolation |
| **S3 Bucket** | AWS S3 | Store model artifacts |
| **ECR** | AWS ECR | Docker image registry |
| **RDS** | AWS RDS | MLflow backend database |
| **ElastiCache** | AWS ElastiCache | Feature store (Redis) |

### Node Groups

- **ml-serving**: `m5.xlarge` (2-10 nodes, always on)
- **ml-training**: `p3.2xlarge` (0-4 nodes, scale to zero when idle)

### Key Commands

```bash
# Preview changes
terraform plan

# Apply infrastructure
terraform apply

# Destroy (careful!)
terraform destroy
```

### Code Reference

See [`infrastructure/terraform/`](../infrastructure/terraform/)

---
*Author: Ram Chandra Chintala*
