variable "project" {
  type    = string
  default = "huangzy-site"
}

variable "region" {
  type    = string
  default = "ap-northeast-1"
}

variable "zone_name" {
  description = "Cloudflare zone"
  type        = string
  default     = "huangzy.cc"
}

variable "domain" {
  description = "Site domain (apex). www redirects here."
  type        = string
  default     = "huangzy.cc"
}

variable "github_repo_subject" {
  description = <<-EOT
    Repository part of the GitHub OIDC "sub" claim allowed to deploy.
    This repo uses GitHub's immutable subject format: owner@ownerId/name@repoId.
    It is tied to the numeric IDs, so a deleted and re-created repo with the same name can't assume the role.
    Check with: gh api repos/<owner>/<repo>/actions/oidc/customization/sub
  EOT
  type        = string
  default     = "hzying19@1277694/huangzy.cc@1486555755"
}

variable "blocked_countries" {
  description = "Optional CloudFront geo restriction (ISO 3166-1 alpha-2 codes). Set in terraform.tfvars; empty = no restriction."
  type        = list(string)
  default     = []
}

variable "alert_email" {
  description = "Where alarms and budget alerts go (set in terraform.tfvars; a confirmation mail arrives after apply)"
  type        = string
}

variable "monthly_budget_usd" {
  type    = number
  default = 5
}
