# All records are DNS only (grey cloud). CloudFront terminates HTTPS.
# Only the records below are managed here; other records in the zone are left alone.
data "cloudflare_zone" "main" {
  filter = {
    name = var.zone_name
  }
}

resource "cloudflare_dns_record" "acm" {
  for_each = {
    for o in aws_acm_certificate.site.domain_validation_options : o.domain_name => o
  }
  zone_id = data.cloudflare_zone.main.zone_id
  name    = trimsuffix(each.value.resource_record_name, ".")
  type    = each.value.resource_record_type
  content = trimsuffix(each.value.resource_record_value, ".")
  ttl     = 300
  proxied = false
  comment = "ACM validation for ${each.key}"
}

# A CNAME at the apex is flattened by Cloudflare into A/AAAA.
resource "cloudflare_dns_record" "apex" {
  zone_id = data.cloudflare_zone.main.zone_id
  name    = var.domain
  type    = "CNAME"
  content = aws_cloudfront_distribution.site.domain_name
  ttl     = 300
  proxied = false
  comment = "${local.name} -> CloudFront"
}

resource "cloudflare_dns_record" "www" {
  zone_id = data.cloudflare_zone.main.zone_id
  name    = "www.${var.domain}"
  type    = "CNAME"
  content = aws_cloudfront_distribution.site.domain_name
  ttl     = 300
  proxied = false
  comment = "${local.name} www -> CloudFront (redirects to apex)"
}
