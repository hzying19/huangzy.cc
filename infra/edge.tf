# ---------- Certificate (must be in us-east-1 for CloudFront). DNS validation via Cloudflare ----------
resource "aws_acm_certificate" "site" {
  provider                  = aws.us_east_1
  domain_name               = var.domain
  subject_alternative_names = ["www.${var.domain}"]
  validation_method         = "DNS"

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_acm_certificate_validation" "site" {
  provider                = aws.us_east_1
  certificate_arn         = aws_acm_certificate.site.arn
  validation_record_fqdns = [for r in cloudflare_dns_record.acm : r.name]
}

# ---------- CloudFront ----------
data "aws_cloudfront_cache_policy" "optimized" {
  name = "Managed-CachingOptimized"
}

data "aws_cloudfront_cache_policy" "disabled" {
  name = "Managed-CachingDisabled"
}

data "aws_cloudfront_origin_request_policy" "all_except_host" {
  name = "Managed-AllViewerExceptHostHeader"
}

data "aws_cloudfront_response_headers_policy" "security" {
  name = "Managed-SecurityHeadersPolicy"
}

resource "aws_cloudfront_origin_access_control" "site" {
  name                              = local.name
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

# Secret header CloudFront adds for the API origin. The Lambda checks it,
# so calling the execute-api URL directly returns 403.
resource "random_password" "origin_secret" {
  length  = 40
  special = false
}

# www / *.cloudfront.net → 301 to the apex. "/foo" → "/foo/". "/foo/" → "/foo/index.html".
# Japanese pages → 302 to /en/ when the browser language is not Japanese (languageRedirect).
resource "aws_cloudfront_function" "router" {
  name    = "${local.name}-router"
  runtime = "cloudfront-js-2.0"
  publish = true
  code    = <<-EOT
    function handler(event) {
      var request = event.request;
      var uri = request.uri;
      if (request.headers.host.value !== '${var.domain}') {
        return redirect('https://${var.domain}' + uri);
      }
      if (uri.endsWith('/')) {
        var moved = languageRedirect(request, uri);
        if (moved) return moved;
        request.uri = uri + 'index.html';
      } else if (!uri.split('/').pop().includes('.')) {
        return redirect(localized('ja', uri) + '/');
      }
      return request;
    }
    // Language choice, for pages only. A /en/ URL asks for English and is never redirected.
    //   ?lang=ja|en (the language switch link) -> remember it in a cookie, go to that version
    //   URL without /en/ -> remembered choice, else the browser language; not Japanese -> /en/
    //   No Accept-Language header (search engine crawlers) -> serve the Japanese page as is
    function languageRedirect(request, uri) {
      var isEnglish = uri.startsWith('/en/');
      var path = isEnglish ? uri.slice(3) : uri;
      var param = request.querystring.lang && request.querystring.lang.value;
      if (param === 'ja' || param === 'en') {
        var chosen = found(localized(param, path));
        chosen.cookies = {
          lang: { value: param, attributes: 'Path=/; Max-Age=31536000; Secure; SameSite=Lax' },
        };
        return chosen;
      }
      if (isEnglish) return null;
      var saved = request.cookies.lang && request.cookies.lang.value;
      var accept = request.headers['accept-language'];
      var lang = 'ja';
      if (saved === 'ja' || saved === 'en') {
        lang = saved;
      } else if (accept) {
        lang = browserLanguage(accept.value);
      }
      return lang === 'en' ? found(localized('en', path)) : null;
    }
    // Japanese or English, whichever has the higher q (first one wins a tie); neither -> English
    function browserLanguage(header) {
      var best = 'en';
      var bestQ = 0;
      header.toLowerCase().split(',').forEach(function (item) {
        var parts = item.split(';');
        var lang = parts[0].trim().split('-')[0];
        var q = 1;
        parts.slice(1).forEach(function (p) {
          var kv = p.trim().split('=');
          if (kv[0] === 'q') q = parseFloat(kv[1]) || 0;
        });
        if ((lang === 'ja' || lang === 'en') && q > bestQ) {
          best = lang;
          bestQ = q;
        }
      });
      return best;
    }
    function localized(lang, path) {
      // Collapse leading slashes: "//host" would redirect to another site
      return (lang === 'en' ? '/en' : '') + path.replace(/^[\/\\]+/, '/');
    }
    function found(location) {
      return {
        statusCode: 302,
        statusDescription: 'Found',
        headers: {
          location: { value: location },
          'cache-control': { value: 'no-store' },
        },
      };
    }
    function redirect(location) {
      return {
        statusCode: 301,
        statusDescription: 'Moved Permanently',
        headers: { location: { value: location } },
      };
    }
  EOT
}

resource "aws_cloudfront_distribution" "site" {
  enabled             = true
  is_ipv6_enabled     = true
  comment             = local.name
  aliases             = [var.domain, "www.${var.domain}"]
  default_root_object = "index.html"
  price_class         = "PriceClass_200"
  http_version        = "http2and3"

  origin {
    origin_id                = "site"
    domain_name              = aws_s3_bucket.site.bucket_regional_domain_name
    origin_access_control_id = aws_cloudfront_origin_access_control.site.id
  }

  origin {
    origin_id   = "api"
    domain_name = replace(aws_apigatewayv2_api.api.api_endpoint, "https://", "")

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }

    custom_header {
      name  = "X-Origin-Verify"
      value = random_password.origin_secret.result
    }
  }

  default_cache_behavior {
    target_origin_id           = "site"
    viewer_protocol_policy     = "redirect-to-https"
    allowed_methods            = ["GET", "HEAD"]
    cached_methods             = ["GET", "HEAD"]
    compress                   = true
    cache_policy_id            = data.aws_cloudfront_cache_policy.optimized.id
    response_headers_policy_id = data.aws_cloudfront_response_headers_policy.security.id

    function_association {
      event_type   = "viewer-request"
      function_arn = aws_cloudfront_function.router.arn
    }
  }

  ordered_cache_behavior {
    path_pattern               = "/api/*"
    target_origin_id           = "api"
    viewer_protocol_policy     = "https-only"
    allowed_methods            = ["GET", "HEAD", "OPTIONS", "PUT", "POST", "PATCH", "DELETE"]
    cached_methods             = ["GET", "HEAD"]
    compress                   = true
    cache_policy_id            = data.aws_cloudfront_cache_policy.disabled.id
    origin_request_policy_id   = data.aws_cloudfront_origin_request_policy.all_except_host.id
    response_headers_policy_id = data.aws_cloudfront_response_headers_policy.security.id
  }

  # 403 = a request CloudFront refuses. Answer with a bare 404 that shows nothing
  # about the site (no name, links or scripts). Missing pages are real 404s (see the
  # ListBucket statement in storage.tf) and get the site's normal 404 page below.
  custom_error_response {
    error_code            = 403
    response_code         = 404
    response_page_path    = "/error.html"
    error_caching_min_ttl = 60
  }

  custom_error_response {
    error_code            = 404
    response_code         = 404
    response_page_path    = "/404.html"
    error_caching_min_ttl = 60
  }

  restrictions {
    geo_restriction {
      restriction_type = length(var.blocked_countries) > 0 ? "blacklist" : "none"
      locations        = var.blocked_countries
    }
  }

  viewer_certificate {
    acm_certificate_arn      = aws_acm_certificate_validation.site.certificate_arn
    ssl_support_method       = "sni-only"
    minimum_protocol_version = "TLSv1.2_2021"
  }
}
