variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "hedge-fund-mlops"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment (dev, staging, production)"
  type        = string
  default     = "production"
}

variable "db_password" {
  description = "RDS database password"
  type        = string
  sensitive   = true
}
