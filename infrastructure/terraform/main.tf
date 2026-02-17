# ──────────────────────────────────────────────────
# Terraform — Cloud Infrastructure
# Provisions AWS resources for the ML platform
#
# Author: Ram Chandra Chintala
# ──────────────────────────────────────────────────

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket = "hedge-fund-mlops-tfstate"
    key    = "infrastructure/terraform.tfstate"
    region = "us-east-1"
  }
}

provider "aws" {
  region = var.aws_region
}

# ─── EKS Cluster ──────────────────────────────
module "eks" {
  source          = "terraform-aws-modules/eks/aws"
  version         = "~> 19.0"
  cluster_name    = "${var.project_name}-cluster"
  cluster_version = "1.28"
  vpc_id          = module.vpc.vpc_id
  subnet_ids      = module.vpc.private_subnets

  eks_managed_node_groups = {
    ml_serving = {
      instance_types = ["m5.xlarge"]
      min_size       = 2
      max_size       = 10
      desired_size   = 3
      labels = {
        workload = "ml-serving"
      }
    }
    ml_training = {
      instance_types = ["p3.2xlarge"]
      min_size       = 0
      max_size       = 4
      desired_size   = 0
      labels = {
        workload = "ml-training"
      }
    }
  }
}

# ─── VPC ──────────────────────────────────────
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"
  name    = "${var.project_name}-vpc"
  cidr    = "10.0.0.0/16"

  azs             = ["${var.aws_region}a", "${var.aws_region}b"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]

  enable_nat_gateway = true
  single_nat_gateway = true
}

# ─── S3 for Artifacts ─────────────────────────
resource "aws_s3_bucket" "ml_artifacts" {
  bucket = "${var.project_name}-artifacts"
  tags = {
    Environment = var.environment
    Project     = var.project_name
    ManagedBy   = "terraform"
  }
}

resource "aws_s3_bucket_versioning" "ml_artifacts" {
  bucket = aws_s3_bucket.ml_artifacts.id
  versioning_configuration {
    status = "Enabled"
  }
}

# ─── ECR for Docker Images ───────────────────
resource "aws_ecr_repository" "model_server" {
  name                 = "${var.project_name}/model-server"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}

# ─── RDS for MLflow Backend ──────────────────
resource "aws_db_instance" "mlflow" {
  identifier             = "${var.project_name}-mlflow"
  engine                 = "postgres"
  engine_version         = "15"
  instance_class         = "db.t3.medium"
  allocated_storage      = 50
  db_name                = "mlflow"
  username               = "mlflow_admin"
  password               = var.db_password
  vpc_security_group_ids = [aws_security_group.rds.id]
  skip_final_snapshot    = true

  tags = {
    Environment = var.environment
    Project     = var.project_name
  }
}

resource "aws_security_group" "rds" {
  name_prefix = "${var.project_name}-rds-"
  vpc_id      = module.vpc.vpc_id

  ingress {
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = module.vpc.private_subnets_cidr_blocks
  }
}

# ─── ElastiCache for Feature Store ───────────
resource "aws_elasticache_cluster" "feature_store" {
  cluster_id           = "${var.project_name}-features"
  engine               = "redis"
  node_type            = "cache.r6g.large"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  port                 = 6379

  tags = {
    Environment = var.environment
    Project     = var.project_name
  }
}
