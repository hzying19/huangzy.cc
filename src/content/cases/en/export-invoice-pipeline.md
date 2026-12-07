---
title: "Export invoice pipeline: 200 million records a month"
summary: "Turned pending goods records into draft invoices for 3,000+ companies. Five redesigns made the batch job retry-safe and able to scale out on Kubernetes."
period: "2022-01 – 2022-07"
role: "Set up the backend module structure; owned the data processing service"
stack: ["Java", "Spring Cloud", "Kafka", "Redis", "Redisson", "MySQL", "MyBatis", "Docker", "Kubernetes", "Jenkins", "Nacos"]
metrics:
  - { value: "200M+", label: "records / month" }
  - { value: "3,000+", label: "companies" }
  - { value: "18", label: "pods in production" }
order: 1
kind: work
---

## Context

An export business tracking system for a large cross-border e-commerce client. Goods records come in from customs and orders, and the system must turn them into draft invoices for each company, following complex split and summary rules.

I designed the module structure of the backend: shared modules plus five services (data collection, data processing, data exchange, collaboration and a scheduler). I owned the **data processing service**. A teammate wrote the invoice rules class; my part was the pipeline around it.

## Five problems, five redesigns

[![Export invoice pipeline: one Kafka message per company, processed by a consumer group of 18 pods](/diagrams/export-invoice-pipeline-en.svg)](/diagrams/export-invoice-pipeline-en.svg)

### 1. One long job → one message per company
An operator creates a batch in the admin console. The service sends one Kafka message per company, so companies run in parallel and one failure does not stop the rest. Every task is idempotent: if invoices already exist for this batch and company, it refuses to run again.

### 2. Tasks stuck "in progress" → heartbeat
If a pod died, its task stayed "in progress" forever. Each worker thread now carries the batch and company ID in its name. A watchdog checks the threads every 30 seconds and refreshes the task's update time. A task with no heartbeat for 30 minutes is sent again.

### 3. Huge UPDATEs → a small link table
At first every run wrote its batch number back onto every pending goods row. On a large table this was slow and caused lock waits. Rows now keep the batch they were loaded in, and a small table links each invoice batch to those goods batches. Reads use MyBatis streaming queries; inserts are sent in batches.

### 4. Deadlocks → add up in memory, write once
Many companies updated the same customs summary rows at the same time. Each task now adds up its totals in memory and writes them once at the end, under a Redisson lock.

### 5. Start from zero on every retry → resume points
A task now has clear steps: generate invoices and keep them in Redis (gzip) → save each invoice in its own transaction → save totals and mark the task done in one transaction → delete the cache. On retry, a complete cache means it skips generation. At the end, the invoice count in the database must equal the generated count.

## Result

- Went live with more than 3,000 companies, about **200 million records a month**.
- Ran on **18 pods** in production. All instances join one Kafka consumer group, and task state lives in MySQL and Redis, so any pod can pick up a retried task. Scaling out is adding pods, up to the partition count.
- Built by Jenkins into Docker images and deployed to Kubernetes; config in Nacos.
- I also fixed production incidents on this system: database transaction timeouts, CPU at 100% and lost Redis cache data.

## What I would do from day one next time

- Design for retry first: idempotency, heartbeat, resume points.
- Treat a mass UPDATE on a hot table as a design smell.
- Add a final count check. Silent data loss is the worst kind of bug.
