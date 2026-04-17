terraform {
  required_version = ">= 1.5.0"

  # Remote state: use backend.hcl (see backend.hcl.example). Example:
  #   terraform init -backend-config=backend.hcl  # backend "s3" {}

  required_providers {
    aws = {
      source = "hashicorp/aws"
      # Pin major: v6 may introduce breaking changes; upgrade deliberately.
      version = ">= 5.50, < 6.0"
    }
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}
