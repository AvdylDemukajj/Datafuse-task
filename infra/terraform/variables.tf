variable "aws_region" {
  type        = string
  description = "AWS region for ECR and IAM resources."
  default     = "eu-central-1"
}

variable "project_name" {
  type        = string
  description = "Tag prefix / ECR repository name prefix (lowercase, DNS-friendly)."
  default     = "datafuse"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,28}[a-z0-9]$", var.project_name))
    error_message = "project_name must be 3-30 chars: start/end alphanumeric, middle may include hyphens (ECR naming)."
  }
}

variable "environment" {
  type        = string
  description = "Environment name (e.g. dev, prod)."
  default     = "dev"
}

variable "github_org" {
  type        = string
  description = "GitHub organization or user (for OIDC trust)."

  validation {
    condition     = length(trimspace(var.github_org)) > 0
    error_message = "github_org must be non-empty."
  }
}

variable "github_repo" {
  type        = string
  description = "Repository name only, without org (for OIDC trust)."

  validation {
    condition     = length(trimspace(var.github_repo)) > 0
    error_message = "github_repo must be non-empty."
  }
}

variable "github_environments" {
  type        = list(string)
  description = "GitHub Actions environments allowed to assume the role (OIDC sub ...:environment:name). Use with branch protection + required reviewers for production."
  default     = []
}

variable "github_branches" {
  type        = list(string)
  description = "Branches allowed to assume the deploy role (OIDC sub ...:ref:refs/heads/...). Can be empty if github_environments is non-empty."
  default     = ["main"]

  validation {
    condition     = length(var.github_branches) > 0 || length(var.github_environments) > 0
    error_message = "Set at least one github_branches entry and/or one github_environments entry for OIDC trust."
  }
}

variable "enable_ecs_deploy_policy" {
  type        = bool
  description = "If true, attach IAM policy allowing ecs:UpdateService on given ARNs (set ECS ARNs after cluster exists)."
  default     = false
}

variable "ecs_update_service_arns" {
  type        = list(string)
  description = "Full ECS service ARNs that GitHub Actions may update (only if enable_ecs_deploy_policy = true)."
  default     = []
}

variable "ecs_task_execution_role_arns" {
  type        = list(string)
  description = "Task execution / task role ARNs for iam:PassRole when pipelines register new task definitions (not required for force-new-deployment only)."
  default     = []
}

variable "ecr_image_tag_mutability" {
  type        = string
  description = "MUTABLE for dev convenience; IMMUTABLE recommended for production (cannot overwrite tags)."
  default     = "MUTABLE"

  validation {
    condition     = contains(["MUTABLE", "IMMUTABLE"], var.ecr_image_tag_mutability)
    error_message = "ecr_image_tag_mutability must be MUTABLE or IMMUTABLE."
  }
}

variable "ecr_keep_last_images" {
  type        = number
  description = "ECR lifecycle: retain the N most recent images per repository (older tags expire)."
  default     = 15

  validation {
    condition     = var.ecr_keep_last_images >= 3 && var.ecr_keep_last_images <= 500
    error_message = "ecr_keep_last_images must be between 3 and 500."
  }
}
