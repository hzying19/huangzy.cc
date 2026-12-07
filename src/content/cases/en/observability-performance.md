---
title: "Performance tuning and monitoring with no inbound access"
summary: "Key APIs took over 5 seconds. Found the bottlenecks with Arthas flame graphs (+30% QPS), and brought Prometheus monitoring into networks that Prometheus could not reach."
period: "2021-08 – 2022-01"
role: "Led the performance and observability work"
stack: ["Java", "Spring Boot", "Arthas", "Prometheus", "Alertmanager", "Grafana", "RocketMQ", "ClickHouse", "Elasticsearch"]
metrics:
  - { value: "+30%", label: "system QPS" }
  - { value: "-30%", label: "disk (ES → ClickHouse)" }
  - { value: "0", label: "firewall changes" }
order: 4
kind: work
---

## Context

A real-name tax service system had key APIs that took **more than 5 seconds**. There was no good monitoring, so the team could not see where the time went.

## Performance

I used Arthas flame graphs on the running services to find the hot paths, fixed them one by one and measured again. **Overall system QPS went up by more than 30%.**

## Monitoring across one-way networks

Prometheus, Alertmanager and Grafana ran in a central network. The apps, VMs and databases ran in each province's own network. The central side could not call into a province, but Prometheus works by **pull**: it must call `/metrics` on every target.

I designed and built two small agents with a message queue in the middle:

[![Prometheus scrapes through a central agent, RocketMQ and a province agent](/diagrams/observability-performance-en.svg)](/diagrams/observability-performance-en.svg)

- The central agent looks like a normal scrape target: `/metrics/{province-topic}/{host}/{port}`.
- It sends the request as an RPC message to that province's topic.
- The province agent connects **out** to RocketMQ, calls the real `/metrics` inside its own network, gzips the text and sends it back.
- For Prometheus, it is just a normal scrape.

Alerts go the other way: Alertmanager calls a webhook on the central agent, which removes duplicates and sends each alert down the same path.

To add a province: deploy one agent, set its topic and add a scrape job. **No firewall change.**

## Log analysis

I also took part in replacing Elasticsearch with ClickHouse for API top-N analysis. With the same data and retention, **disk usage went down by 30%**.

## What I learned

- Measure first. A flame graph beats guessing.
- When you can't change the network, change the path. Make the new part look like something the tool already knows.
- Keep agents simple. They only forward and compress; Prometheus still does the real work.
- Test the whole path after every deploy. Our deploy guide ended with one `curl` through both agents for each province.
