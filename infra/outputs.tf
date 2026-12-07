output "site_url" {
  value = "https://${var.domain}"
}

output "bucket" {
  value = aws_s3_bucket.site.bucket
}

output "distribution_id" {
  value = aws_cloudfront_distribution.site.id
}

output "cloudfront_domain" {
  value = aws_cloudfront_distribution.site.domain_name
}

output "deploy_role_arn" {
  description = "Set as the GitHub Actions secret AWS_DEPLOY_ROLE_ARN (contains the account ID, keep it out of the repo)"
  value       = aws_iam_role.deploy.arn
  sensitive   = true
}
