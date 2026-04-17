# Terraform — ECR + GitHub OIDC

This stack creates:

- **Two ECR repositories**: `{project_name}-api`, `{project_name}-web` (lifecycle keeps the **N** most recent images; see `ecr_keep_last_images`)
- **IAM OIDC provider** for `token.actions.githubusercontent.com`
- **IAM role** for GitHub Actions: ECR push (+ optional `ecs:UpdateService`)

It does **not** create VPC, ECS, RDS, or ElastiCache (avoid accidental cost). Add those with your org’s modules or extend this repo.

## Repository layout (this folder)

| File | Purpose |
|------|---------|
| `versions.tf` | Terraform / AWS provider constraints; default resource tags |
| `variables.tf` | Inputs + validation (`project_name`, GitHub OIDC, ECR options) |
| `locals.tf` | Derived values (OIDC `sub` subjects for branches + environments) |
| `ecr.tf` | Repositories + lifecycle |
| `iam_github_oidc.tf` | OIDC provider, trust policy, deploy role, policies |
| `outputs.tf` | ECR URLs, role ARN, OIDC provider ARN, repo names |
| `backend.hcl.example` | Template for **remote state** (S3 + DynamoDB lock) |
| `terraform.tfvars.example` | Copy to `terraform.tfvars` (not committed) |

## Usage

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars (github_org, github_repo, region, optional github_environments).

terraform init
terraform plan
terraform apply
```

### Remote state (recommended for teams)

1. Create an S3 bucket (versioning, encryption) and a DynamoDB table for locking (org-wide).
2. Copy `backend.hcl.example` → `backend.hcl`, fill bucket/key/region/table; **do not commit** if it contains account-specific names.
3. Add a `backend "s3" {}` block to `versions.tf` (or a dedicated `backend.tf`) **or** pass config only at init:

```bash
terraform init -backend-config=backend.hcl
```

## GitHub OIDC trust (branches vs environments)

The role trust policy allows `sts:AssumeRoleWithWebIdentity` when the JWT **`sub`** matches one of:

- **Branch**: `repo:ORG/REPO:ref:refs/heads/<branch>` — from `github_branches`
- **Environment**: `repo:ORG/REPO:environment:<name>` — from `github_environments`

You must set **at least one** branch and/or environment (`variables.tf` validation). For production, prefer **GitHub Environments** with required reviewers + `github_branches = []` or a narrow branch list.

Reference: [Configuring OpenID Connect in Amazon Web Services](https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services)

## IAM notes

- Deploy role **`max_session_duration`** is **3600** seconds (align with workflow `aws-actions/configure-aws-credentials` session needs).
- **ECS optional policy** allows `DescribeServices` and `UpdateService` only on the ARNs you list.
- **`iam:PassRole`** (if you set `ecs_task_execution_role_arns`) is limited with `iam:PassedToService = ecs-tasks.amazonaws.com`.

## Outputs (after apply)

| Output | Use |
|--------|-----|
| `github_actions_role_arn` | GitHub variable `AWS_ROLE_ARN` |
| `aws_region` | GitHub variable `AWS_REGION` |
| `ecr_api_repository_url` / `ecr_web_repository_url` | `docker push` targets |
| `ecr_repository_names` | Must match `ECR_*` vars in Actions if overridden |
| `github_oidc_provider_arn` | Auditing / importing into another stack |

## GitHub repository variables

After `apply`, set in **Settings → Secrets and variables → Actions → Variables**:

| Variable | Value |
|----------|--------|
| `AWS_ROLE_ARN` | Output `github_actions_role_arn` |
| `AWS_REGION` | Same as `aws_region` |

Optional (to enable ECS force-new-deployment from the workflow):

| Variable | Value |
|----------|--------|
| `ECS_CLUSTER` | Cluster name |
| `ECS_SERVICE_API` | API service |
| `ECS_SERVICE_WORKER` | Worker service |
