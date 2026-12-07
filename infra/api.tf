# ---------- Visit counter: API Gateway (HTTP API) → Lambda → DynamoDB ----------
# Built by Maven (scripts/tf.sh runs `mvn package` before plan/apply). The build is
# reproducible, so the hash only changes when the code or dependencies change.
locals {
  visits_jar = "${path.module}/../lambda/visits/target/visits.jar"
}

resource "aws_dynamodb_table" "visits" {
  name         = "${local.name}-visits"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "pk"

  attribute {
    name = "pk"
    type = "S"
  }

  point_in_time_recovery {
    enabled = false
  }
}

data "aws_iam_policy_document" "lambda_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "visits" {
  name               = "${local.name}-visits"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

resource "aws_cloudwatch_log_group" "visits" {
  name              = "/aws/lambda/${local.name}-visits"
  retention_in_days = 30
}

# Least privilege: write its own logs, read/update one table.
data "aws_iam_policy_document" "visits" {
  statement {
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.visits.arn}:*"]
  }
  statement {
    actions   = ["dynamodb:GetItem", "dynamodb:UpdateItem"]
    resources = [aws_dynamodb_table.visits.arn]
  }
}

resource "aws_iam_role_policy" "visits" {
  name   = "visits"
  role   = aws_iam_role.visits.id
  policy = data.aws_iam_policy_document.visits.json
}

# Java 21 + SnapStart: Lambda snapshots the initialised JVM (SDK client already built
# and primed) when a version is published, and restores it instead of a cold start.
resource "aws_lambda_function" "visits" {
  function_name    = "${local.name}-visits"
  role             = aws_iam_role.visits.arn
  runtime          = "java21"
  architectures    = ["arm64"]
  handler          = "cc.huangzy.visits.handler.VisitsHandler::handleRequest"
  filename         = local.visits_jar
  source_code_hash = filebase64sha256(local.visits_jar)
  memory_size      = 512
  timeout          = 10
  publish          = true

  snap_start {
    apply_on = "PublishedVersions"
  }

  environment {
    variables = {
      TABLE         = aws_dynamodb_table.visits.name
      ORIGIN_SECRET = random_password.origin_secret.result
      # C1 only: less JIT work, which suits a short-lived function.
      JAVA_TOOL_OPTIONS = "-XX:+TieredCompilation -XX:TieredStopAtLevel=1"
    }
  }

  logging_config {
    log_format = "Text"
    log_group  = aws_cloudwatch_log_group.visits.name
  }

  depends_on = [aws_iam_role_policy.visits]
}

# API Gateway calls this alias, which always points to the latest published (snapshotted) version.
resource "aws_lambda_alias" "visits_live" {
  name             = "live"
  function_name    = aws_lambda_function.visits.function_name
  function_version = aws_lambda_function.visits.version
}

resource "aws_apigatewayv2_api" "api" {
  name          = "${local.name}-api"
  protocol_type = "HTTP"
}

resource "aws_apigatewayv2_integration" "visits" {
  api_id                 = aws_apigatewayv2_api.api.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_alias.visits_live.invoke_arn
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "visits" {
  for_each  = toset(["GET", "POST"])
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "${each.key} /api/visits"
  target    = "integrations/${aws_apigatewayv2_integration.visits.id}"
}

# Throttling: 5 requests/second, burst 10, for the whole API. Over the limit → 429.
resource "aws_apigatewayv2_stage" "default" {
  api_id      = aws_apigatewayv2_api.api.id
  name        = "$default"
  auto_deploy = true

  default_route_settings {
    throttling_burst_limit = 10
    throttling_rate_limit  = 5
  }
}

resource "aws_lambda_permission" "apigw" {
  statement_id  = "AllowApiGateway"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.visits.function_name
  qualifier     = aws_lambda_alias.visits_live.name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.api.execution_arn}/*/*/api/visits"
}
