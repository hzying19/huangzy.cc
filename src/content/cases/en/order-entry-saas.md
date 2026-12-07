---
title: "AI order entry SaaS on AWS"
summary: "A personal SaaS for Japanese wholesalers: FAX and email orders → AI draft → human check → CSV. Running on AWS with Cognito, SES inbound mail, CloudFront and Terraform."
period: "2026-12 –"
role: "Personal project: product, design, backend, frontend, infrastructure"
stack: ["Java 21", "Spring Boot", "MyBatis", "MySQL", "Redis", "React", "AWS EC2", "CloudFront", "S3", "Cognito", "SES", "ECR", "SSM", "CloudWatch", "SNS", "Terraform"]
metrics:
  - { value: "Live", label: "on AWS" }
  - { value: "~$22", label: "per month today" }
  - { value: "1 cmd", label: "to deploy" }
order: 11
kind: cloud
---

## What it does

Many Japanese wholesalers still receive orders by FAX, email and photos, and staff type them in by hand. This service reads each order with AI, matches the products, and shows the draft next to the original so a person can check it quickly. The result is exported as CSV in each wholesaler's own format.

I build it alone as a side project: product idea, backend, frontend and AWS.

*A demo can be shown in an interview.*

## Architecture today

[![Current architecture of the order entry SaaS](/diagrams/order-entry-saas-en.svg)](/diagrams/order-entry-saas-en.svg)

- **Origin protection.** The EC2 security group only allows CloudFront, and Caddy rejects requests without a secret origin header.
- **Infrastructure as code.** Network, EC2, Cognito, SES, S3, DNS and alarms are all Terraform.
- **Deploy.** One script builds the images, pushes them to ECR and starts them on EC2 through SSM, with no SSH. A frontend-only change has no downtime.
- **Monitoring.** CloudWatch alarms → SNS: traffic spikes, 5xx, CPU credits, dead-letter queue for inbound mail, and automatic recovery on hardware failure.
- **Cost control.** A per-company daily limit on AI calls, shown in the UI.

## Why one EC2 first

I chose the smallest setup that is safe enough (about 22 USD a month) and wrote down the target architecture for real customers:
CloudFront → internal ALB → ECS Fargate, RDS, ElastiCache, deploys from GitHub Actions with OIDC (about 110 USD a month). Starting small kept the cost low while there are no paying users, and the code does not change between the two.

## What I learned

- Start with the cheapest design that is still secure, and keep the upgrade path written down.
- Keep demo logic apart from normal logic, in its own packages.
- Put cost limits into the product, not only into the AWS bill.
