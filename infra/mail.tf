# ---------- Mail for contact@<domain> ----------
# Receiving: Cloudflare Email Routing forwards contact@ to a private inbox. It was enabled
# in the Cloudflare dashboard; its MX and DKIM records are locked by Cloudflare and are
# not managed here.
# Replying: the inbox sends as contact@<domain> through Google's SMTP ("Send mail as"),
# so SPF must allow both Cloudflare (forwarding) and Google (sending).

resource "cloudflare_dns_record" "spf" {
  zone_id = data.cloudflare_zone.main.zone_id
  name    = var.domain
  type    = "TXT"
  content = "\"v=spf1 include:_spf.mx.cloudflare.net include:_spf.google.com ~all\""
  ttl     = 300
  comment = "${local.name} SPF: Cloudflare Email Routing + Google (send as)"
}

# Monitoring-only policy: tells receivers the domain has a DMARC policy, never rejects mail.
resource "cloudflare_dns_record" "dmarc" {
  zone_id = data.cloudflare_zone.main.zone_id
  name    = "_dmarc.${var.domain}"
  type    = "TXT"
  content = "\"v=DMARC1; p=none\""
  ttl     = 300
  comment = "${local.name} DMARC (p=none)"
}
