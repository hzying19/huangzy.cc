# huangzy.cc

Personal portfolio site of Zhongying Huang (Japanese / English), and a small AWS project in its own right.

## Architecture

```text
Browser ──HTTPS──▶ CloudFront ──OAC──▶ S3 (private bucket, static pages built by Astro)
                      │  └─ CloudFront Function: www → apex, /path → /path/index.html
                      └─ /api/* ──▶ API Gateway (HTTP API, throttled) ──▶ Lambda alias (Java 21, SnapStart) ──▶ DynamoDB

GitHub Actions ──OIDC──▶ IAM role (S3 sync + invalidation only)
CloudWatch alarms + AWS Budgets ──▶ SNS ──▶ email
DNS: Cloudflare (DNS only), certificate: ACM (us-east-1)
```

Everything under `infra/` is Terraform. No resource is created by hand.

## Layout

| Path | What |
|---|---|
| `src/content/cases/{ja,en}/` | Case studies (Markdown) |
| `src/i18n.ts` | UI text, work history, education |
| `src/components/`, `src/layouts/`, `src/pages/` | Astro pages |
| `tools/diagrams.py` | Generates the architecture diagrams → `public/diagrams/*-{ja,en}.svg` |
| `lambda/visits/` | Visit counter: Java 21, AWS SDK v2, Lambda SnapStart with CRaC priming; JUnit 5 tests (`mvn -f lambda/visits/pom.xml test`) |
| `infra/` | Terraform |
| `.github/workflows/deploy.yml` | Build, test and deploy on push to `main` |
| `scripts/` | `tf.sh` (Terraform wrapper), `deploy.sh` (manual deploy) |

## Commands

```bash
npm install
npm run dev          # local preview at http://localhost:4321
mvn -f lambda/visits/pom.xml test   # Lambda unit tests (JDK 21)
npm run build        # → dist/
python3 tools/diagrams.py   # regenerate diagrams after editing them

scripts/tf.sh plan   # builds the Lambda jar first; needs infra/backend.hcl, infra/terraform.tfvars and a Cloudflare token
scripts/tf.sh apply
scripts/deploy.sh    # manual deploy (normally CI does this)
```

## Security notes

- The S3 bucket is private; only this CloudFront distribution can read it (OAC + bucket policy, TLS only).
- CI has no AWS keys. It assumes an IAM role through GitHub OIDC; the trust policy allows only `main` of this repository, and the role can only write to this bucket and invalidate this distribution.
- The API only answers requests that come through CloudFront (secret origin header checked in Lambda) and is throttled at API Gateway.
- The Lambda role can only read/update its own DynamoDB table and write its own logs.
