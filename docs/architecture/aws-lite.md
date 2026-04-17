# AWS-lite mapping

This repository is intentionally **local-first** (`docker compose`), but the components map cleanly to AWS:

- `web` (Next.js) → **ECS Fargate** (optional **Amplify** / **S3 + CloudFront**)
- `api` (FastAPI) → **ECS Fargate** behind an **Application Load Balancer**
- `worker` (Celery) → **ECS Fargate** worker (private subnets, no public IP)
- `redis` → **Amazon ElastiCache for Redis** (broker `/0`, result backend `/1` on same cluster unless policy says otherwise)
- `postgres` → **Amazon RDS for PostgreSQL**
- Images → **Amazon ECR**
- Secrets → **AWS Secrets Manager** or **SSM Parameter Store**
- Logs/metrics → **Amazon CloudWatch**

**Full deploy guide** (architecture, roles, Terraform, CI/CD): **[aws-deployment.md](./aws-deployment.md)**.
