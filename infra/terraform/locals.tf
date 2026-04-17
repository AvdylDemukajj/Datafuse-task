locals {
  # GitHub OIDC "sub" can be branch-based (refs/heads/...) or environment-based (environment:...).
  # See: https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services
  github_oidc_subjects = distinct(concat(
    [for b in var.github_branches : "repo:${var.github_org}/${var.github_repo}:ref:refs/heads/${b}"],
    [for e in var.github_environments : "repo:${var.github_org}/${var.github_repo}:environment:${e}"],
  ))
}
