output "eks_cluster_endpoint" {
  value = module.eks.cluster_endpoint
}

output "ecr_repository_url" {
  value = aws_ecr_repository.model_server.repository_url
}

output "s3_artifact_bucket" {
  value = aws_s3_bucket.ml_artifacts.bucket
}

output "rds_endpoint" {
  value = aws_db_instance.mlflow.endpoint
}

output "redis_endpoint" {
  value = aws_elasticache_cluster.feature_store.cache_nodes[0].address
}
