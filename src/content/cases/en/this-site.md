---
title: "This site: AWS, built as code"
summary: "A static site on S3 and CloudFront with a small Java serverless API. Every resource is Terraform; site deploys run in GitHub Actions with OIDC and no long-lived keys. Lambda SnapStart cut the Java cold start from about 4.5 s to 0.6 s. The source is public."
period: "2026-12 –"
role: "Everything: design, build, operation"
stack: ["AWS S3", "CloudFront (OAC)", "ACM", "CloudFront Functions", "API Gateway", "Lambda (Java 21, SnapStart)", "DynamoDB", "IAM", "CloudWatch", "AWS Budgets", "Terraform", "GitHub Actions (OIDC)", "AWS SDK for Java v2", "JUnit 5", "Astro"]
metrics:
  - { value: "100%", label: "Terraform" }
  - { value: "0", label: "long-lived AWS keys in CI" }
  - { value: "4.5 s → 0.6 s", label: "Java cold start with SnapStart" }
  - { value: "< $1", label: "per month" }
order: 10
kind: cloud
---

## Goals

- Show my cloud skills with something a reviewer can open and check, not only words.
- Keep it cheap, secure by default and fully reproducible.

## Architecture

[![Architecture of this site](/diagrams/this-site-en.svg)](/diagrams/this-site-en.svg)

## Key decisions

- **Private S3 bucket + Origin Access Control.** The bucket is not public; only this CloudFront distribution can read it.
- **OIDC instead of access keys.** GitHub Actions gets short-lived credentials for one IAM role, limited to this repository's main branch and to the deploy actions it needs.
- **Least privilege.** The Lambda role can only read and update one DynamoDB table and write its own logs.
- **Guard rails.** CloudWatch alarms for 5xx errors and Lambda errors; an AWS Budgets alert if the monthly cost goes over a small limit; API Gateway throttling.
- **Everything as code.** One `terraform apply` creates the whole stack; nothing is clicked in the console.

- **Origin protection for the API.** CloudFront adds a secret header; the Lambda rejects any request without it, so the raw API Gateway URL is useless.
- **Tests before deploy.** The pipeline runs the Lambda unit tests (JUnit 5) and the site build; a failure stops the deploy.

## Why Java for such a small function

Honestly, a visit counter is a better fit for Node.js or Python: a few KB of code, 128 MB of memory and a fast cold start. I chose Java on purpose, because Java on AWS is the job I want, and the code here should show it: layered packages, AWS SDK for Java v2, JUnit tests and a Maven build.

The known cost of Java on Lambda is the cold start. I handled it like this:

- **Lambda SnapStart.** When a version is published, Lambda runs the init code once, snapshots the JVM and restores new environments from it. API Gateway calls an alias that always points to the latest snapshotted version.
- **Priming before the snapshot.** A CRaC `beforeCheckpoint` hook does one DynamoDB read, so the SDK classes (serialization, request signing, HTTP) are already loaded and warmed in the snapshot. It only reads, so it never changes the count.
- **Small dependency set.** The lightweight `UrlConnectionHttpClient` instead of Netty or Apache HTTP, and no framework. The client is built once in the init phase.
- **C1 compiler only** (`-XX:TieredStopAtLevel=1`): less JIT work for a short-lived function.

Measured on this function (512 MB, arm64, read request):

| | Init / restore | First request | Total |
|---|---|---|---|
| Without SnapStart (5 forced cold starts) | 1.3–1.6 s | 2.9–3.1 s | about 4.3–4.8 s |
| With SnapStart (6 new environments) | 0.26–0.44 s | 0.23–0.29 s | about 0.5–0.7 s |
| Warm | — | 30–90 ms | — |

The page never waits for this API anyway: the count is not shown on the page, and each browser session sends one request in the background after the page has loaded.

## What it costs

With this traffic almost everything is inside the AWS free tier: well under 1 USD a month. A budget alert fires long before it could matter.
