# GitHub Actions OIDC → IAM role (no long-lived AWS keys in GitHub).
# https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services

data "aws_iam_policy_document" "github_oidc_trust" {
  statement {
    effect = "Allow"
    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }
    actions = ["sts:AssumeRoleWithWebIdentity"]

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringLike"
      variable = "token.actions.githubusercontent.com:sub"
      values   = local.github_oidc_subjects
    }
  }
}

resource "aws_iam_openid_connect_provider" "github" {
  url = "https://token.actions.githubusercontent.com"

  client_id_list = [
    "sts.amazonaws.com",
  ]

  # GitHub publishes multiple intermediate certs; include common thumbprints per AWS guidance.
  thumbprint_list = [
    "6938fd4d98bab03faadb97b34396831e3780aea1",
    "1b511abead59c6ce207b398f118b872933045efd",
  ]
}

resource "aws_iam_role" "github_actions_deploy" {
  name                 = "${var.project_name}-github-actions-ecr-${var.environment}"
  assume_role_policy   = data.aws_iam_policy_document.github_oidc_trust.json
  max_session_duration = 3600
}

data "aws_iam_policy_document" "github_ecr_push" {
  statement {
    sid    = "GetAuthToken"
    effect = "Allow"
    actions = [
      "ecr:GetAuthorizationToken",
    ]
    resources = ["*"]
  }

  statement {
    sid    = "PushImages"
    effect = "Allow"
    actions = [
      "ecr:BatchCheckLayerAvailability",
      "ecr:GetDownloadUrlForLayer",
      "ecr:BatchGetImage",
      "ecr:PutImage",
      "ecr:InitiateLayerUpload",
      "ecr:UploadLayerPart",
      "ecr:CompleteLayerUpload",
    ]
    resources = [
      aws_ecr_repository.api.arn,
      aws_ecr_repository.web.arn,
    ]
  }
}

resource "aws_iam_role_policy" "github_ecr_push" {
  name   = "ecr-push"
  role   = aws_iam_role.github_actions_deploy.id
  policy = data.aws_iam_policy_document.github_ecr_push.json
}

data "aws_iam_policy_document" "github_ecs_optional" {
  count = var.enable_ecs_deploy_policy && length(var.ecs_update_service_arns) > 0 ? 1 : 0

  # Scoped to target services only (no ecs:DescribeTaskDefinition on *).
  statement {
    sid    = "DescribeService"
    effect = "Allow"
    actions = [
      "ecs:DescribeServices",
    ]
    resources = var.ecs_update_service_arns
  }

  statement {
    sid    = "UpdateService"
    effect = "Allow"
    actions = [
      "ecs:UpdateService",
    ]
    resources = var.ecs_update_service_arns
  }

  dynamic "statement" {
    for_each = length(var.ecs_task_execution_role_arns) > 0 ? [1] : []
    content {
      sid    = "PassRoleToECS"
      effect = "Allow"
      actions = [
        "iam:PassRole",
      ]
      resources = var.ecs_task_execution_role_arns

      condition {
        test     = "StringEquals"
        variable = "iam:PassedToService"
        values   = ["ecs-tasks.amazonaws.com"]
      }
    }
  }
}

resource "aws_iam_role_policy" "github_ecs_deploy" {
  count = length(data.aws_iam_policy_document.github_ecs_optional) > 0 ? 1 : 0

  name   = "ecs-update-service"
  role   = aws_iam_role.github_actions_deploy.id
  policy = data.aws_iam_policy_document.github_ecs_optional[0].json
}
