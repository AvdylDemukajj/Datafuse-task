# AWS deployment — Datafuse (reference architecture)

This document turns the **local-first** `docker compose` stack into a **production-style** AWS layout: **ECS Fargate** for `api` / `worker` / optional `web`, **RDS PostgreSQL**, **ElastiCache (Redis)**, **ALB** for the HTTP API, **ECR** for images, **Secrets Manager** (or SSM) for credentials, **CloudWatch** for logs and metrics.

For a short component mapping only, see [`aws-lite.md`](./aws-lite.md).

---

## Reference architecture
## Image architecture (AWS Reference Architecture.png)

```mermaid
flowchart TB
  subgraph edge[Edge]
    Users([Users])
    CF[Optional CloudFront]
  end
  subgraph public[Public subnets]
    ALB[Application Load Balancer]
  end
  subgraph private[Private subnets]
    API[ECS Fargate - API]
    WRK[ECS Fargate - Worker]
    WEB[ECS Fargate or Amplify / S3 - Web]
  end
  subgraph data[Data layer - private]
    RDS[(RDS PostgreSQL)]
    REDIS[(ElastiCache Redis)]
  end
  subgraph support[Platform]
    ECR[ECR]
    SM[Secrets Manager / SSM]
    CW[CloudWatch Logs]
  end
  Users --> CF
  CF --> ALB
  Users --> ALB
  ALB --> API
  API --> RDS
  API --> REDIS
  WRK --> RDS
  WRK --> REDIS
  WEB -. optional .-> API
  API --> CW
  WRK --> CW
  ECR -. images .-> API
  ECR -. images .-> WRK
  ECR -. images .-> WEB
  SM -. env at runtime .-> API
  SM -. env at runtime .-> WRK
```

**Next.js (`web`)** options (pick one):

- **ECS Fargate** behind ALB (or shared ALB with path routing) — mirrors Compose; use **standalone** image as today.
- **AWS Amplify Hosting** or **S3 + CloudFront** — often cheaper for static/SSR patterns; set `NEXT_PUBLIC_API_BASE_URL` to the public API URL.

---

## Role-based review (condensed)

| Role | Perspective |
|------|-------------|
| **Senior Solution Architect** | Keep a **single VPC** with **public subnets** (ALB only) and **private subnets** (tasks, RDS, Redis). Prefer **one Redis cluster** with **DB `0` broker / DB `1` result backend** (same as local Compose) unless policy requires separation. Document **RPO/RTO** for RDS (Multi-AZ, backups). |
| **Senior Cloud Engineer** | **Security groups**: ALB → API only on `8000`/`443`; API/Worker → RDS `5432` and Redis `6379` from self SG only; **no public IP** on worker tasks. Use **VPC endpoints** for ECR/Logs/Secrets in locked-down environments to avoid NAT cost and exposure. |
| **Senior AWS Developer** | **Task definitions**: `api` and `worker` can share the **same ECR image** with different `command` (Uvicorn vs Celery). Inject `DATABASE_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` from **Secrets Manager** (`valueFrom` ARN). Use **`sslmode=require`** on RDS URLs. |
| **Senior DevOps** | **IaC**: Terraform (or CDK) owns VPC, ECS, RDS, ElastiCache, ALB. **State** in S3 + DynamoDB lock. **CI**: GitHub Actions **OIDC** → IAM role (no long-lived keys). Pipeline: build → **ECR push** → `ecs update-service` (or CodeDeploy blue/green for stricter rollouts). |
| **Senior AWS DevOps** | **Observability**: structured logs to **CloudWatch Logs**; metric filters / alarms on **5xx**, **CPU**, **RDS** `FreeStorageSpace`, **ElastiCache** evictions. **Migrations**: run `alembic upgrade head` as a **one-off ECS task** or init container before traffic. **Secrets rotation**: RDS IAM auth or Secrets Manager rotation for passwords. |

---

## Security baseline

- **RDS** and **ElastiCache** only in **private subnets**; **no** `0.0.0.0/0` on database SGs.
- **Least-privilege IAM**: separate **task execution role** (pull image, logs, secrets) and **task role** (if apps call AWS APIs).
- **ALB** terminates TLS; target group **IP** type for `awsvpc` Fargate.
- **GitHub → AWS**: **OIDC** role with **repository** and optional **environment** conditions (see `infra/terraform`).

---

## Redis and Celery chord

Local Compose uses **one** Redis instance with:

- `CELERY_BROKER_URL=redis://...:6379/0`
- `CELERY_RESULT_BACKEND=redis://...:6379/1`

On **ElastiCache**, the same pattern applies: **one replication group**, two logical databases (`/0` and `/1`). If your org forbids multiple DB indexes, split into **two clusters** and update URLs accordingly.

---

## CI/CD hardening (summary)

- GitHub Actions uses **pinned action patch versions**, **OIDC** with a named role session, **strict bash** (`set -euo pipefail`), **BuildKit**, **job timeouts**, and **concurrency groups** so parallel pushes do not interleave deploys.
- Terraform **validates** GitHub identifiers, pins the AWS provider to **5.x**, sets **explicit ECR encryption (AES256)**, and supports **IMMUTABLE** tags for production ECR repos.

## Terraform module layout (`infra/terraform`)

| Area | Files | Notes |
|------|--------|--------|
| Core | `versions.tf`, `variables.tf`, `locals.tf` | Provider pin `<6.0`; default tags; OIDC `sub` list = branches ∪ environments |
| ECR | `ecr.tf` | Repos `{project}-api` / `{project}-web`; lifecycle count from `ecr_keep_last_images` |
| IAM / OIDC | `iam_github_oidc.tf` | Federated trust on `token.actions.githubusercontent.com`; role session cap 1h |
| Outputs | `outputs.tf` | ECR URLs, `github_actions_role_arn`, `github_oidc_provider_arn`, repo names |
| State | `backend.hcl.example` | S3 object + DynamoDB table for lock; `terraform init -backend-config=backend.hcl` |

### Remote state and locking

- Store state in **S3** (versioning + encryption); use **DynamoDB** for **state locking** so concurrent applies do not corrupt state.
- **Never** commit `terraform.tfstate` or real `backend.hcl` with sensitive bucket names if your policy treats them as internal.

### OIDC trust model

- **Branch-based** workflows match `repo:ORG/REPO:ref:refs/heads/<branch>`.
- **GitHub Environment** deployments match `repo:ORG/REPO:environment:<name>` (use for prod gates).
- At least one of `github_branches` or `github_environments` must be non-empty in Terraform variables.

### Audit and compliance (optional, enterprise)

- Enable **AWS CloudTrail** (org trail) for management events; ship logs to **S3** with retention and optional **KMS**.
- Restrict **who** can pass `iam:PassRole` to `ecs-tasks.amazonaws.com`; review **IAM Access Analyzer** periodically for public access.

## Bootstrap (Terraform + CI)

1. **Prerequisites**: AWS account, `terraform >= 1.5`, GitHub repo name for OIDC trust.
2. **Apply foundation** (ECR + GitHub OIDC role): see [`infra/terraform/README.md`](../../infra/terraform/README.md).
3. **Configure GitHub**: add repository variables `AWS_ROLE_ARN` (Terraform output) and `AWS_REGION`.
4. **Provision** VPC, ECS cluster, ALB, RDS, ElastiCache (your team’s modules or AWS samples) — not fully generated in this repo to avoid accidental cost; the included Terraform focuses on **safe, repeatable ECR + OIDC**.
5. **Run workflow** [`.github/workflows/deploy-aws.yml`](../../.github/workflows/deploy-aws.yml) to push images; then point ECS services at new task definitions or enable the optional ECS update step when `ECS_CLUSTER` / `ECS_SERVICE_*` are set.

---

## Operational checklist

- [ ] RDS backups + Multi-AZ (prod).
- [ ] `DATABASE_URL` includes TLS for RDS (`sslmode=require`).
- [ ] Worker service has **no** public IP; can reach Redis and RDS only.
- [ ] Alembic migrations applied before or during rollout.
- [ ] CloudWatch alarms on ALB + ECS + RDS.
- [ ] Terraform remote state (S3 + DynamoDB).

---

## References (AWS)

- [ALB with ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/alb.html)
- [Inbound connectivity best practices](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/networking-inbound.html)
- [ECS Express Mode + GitHub Actions (OIDC)](https://aws.amazon.com/blogs/containers/automated-deployments-with-github-actions-for-amazon-ecs-express-mode/)
