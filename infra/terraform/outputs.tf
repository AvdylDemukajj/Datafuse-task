output "ecr_api_repository_url" {
  description = "docker push target for API/worker image (same image, different ECS commands)."
  value       = aws_ecr_repository.api.repository_url
}

output "ecr_web_repository_url" {
  description = "docker push target for Next.js web image."
  value       = aws_ecr_repository.web.repository_url
}

output "github_actions_role_arn" {
  description = "Set as GitHub Actions variable AWS_ROLE_ARN (OIDC)."
  value       = aws_iam_role.github_actions_deploy.arn
}

output "aws_region" {
  value = var.aws_region
}

output "github_oidc_provider_arn" {
  description = "Useful when importing this provider into another stack or auditing IAM."
  value       = aws_iam_openid_connect_provider.github.arn
}

output "ecr_repository_names" {
  description = "Must match GitHub Actions vars ECR_API_REPOSITORY / ECR_WEB_REPOSITORY if overridden."
  value = {
    api = aws_ecr_repository.api.name
    web = aws_ecr_repository.web.name
  }
}
