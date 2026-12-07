---
title: "Multi-level config center across isolated networks"
summary: "Designed a cloud → regional node → SDK config center for apps in province networks that could not reach the cloud. Hot reload by long polling, encryption, rollback."
period: "2019-05 – 2022-02"
role: "Owner: requirements, design, schedule and most of the code"
stack: ["Java", "Spring Boot", "Apollo (extended)", "Long polling", "RSA / SM4", "Redis lock", "MySQL"]
metrics:
  - { value: "~3", label: "provinces" }
  - { value: "3", label: "levels" }
  - { value: "JDK 7+", label: "client support" }
order: 2
kind: work
---

## Context

In tax software, the same product runs separately in each province. Developers, delivery teams and regional staff all need to change switches, parameters and service addresses, and each region needs its own values for development, test and production.

The hard part was the network: **apps inside a province network could not connect to the cloud.** A normal central config server was not an option.

I owned this project from the start: gathered requirements, designed the system, planned the work for a small team and wrote most of the code. It covered about three provinces.

## Design

[![Multi-level config center: cloud, regional nodes and apps](/diagrams/multi-level-config-center-en.svg)](/diagrams/multi-level-config-center-en.svg)

### Levels instead of one central server
Config flows from the cloud console to regional config nodes, then to the apps. Each node only knows its parent and pulls new releases from it (every 10 seconds by default). Adding a region does not change the levels above it.

### Long polling for apps
An app keeps a request open. When config changes, the node answers at once, so the app gets the new value without a restart.

### Data also flows up
The client SDK reports which apps are online and which config items they use. Each level forwards this to its parent, so the central team can see real usage across regions before changing anything.

### Security and safety
Traffic between levels, and between nodes and apps, can be encrypted with RSA or SM4 (Chinese national standard). A wrong release can roll back to the last published value. Config import is protected by a distributed lock.

### Support for old systems
The client is built on the open-source Apollo client, which I extended to work with JDK 7, Spring XML, Spring Boot and Spring Cloud. To make old Spring XML apps work, I fixed three issues by reading Spring source code: prototype beans keeping old values, conflicts with existing placeholder configurers, and a usage report built from Apollo's own `@Value` registry.

## What I learned

- In a multi-level system, keep each level simple. A node should only know its parent.
- Build the path back up from the start. Without usage data, you don't know what is safe to change.
- A platform only helps if the old systems can use it too.
