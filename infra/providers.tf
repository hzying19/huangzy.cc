locals {
  name = var.project
  tags = {
    Project = var.project
    Env     = "prod"
  }
}

provider "aws" {
  region = var.region
  default_tags { tags = local.tags }
}

# CloudFront certificates and CloudFront metrics/alarms live in us-east-1.
provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"
  default_tags { tags = local.tags }
}

# Token comes from CLOUDFLARE_API_TOKEN (set by scripts/tf.sh).
provider "cloudflare" {}
