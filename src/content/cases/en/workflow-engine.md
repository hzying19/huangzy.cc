---
title: "A workflow engine inspired by MyBatis"
summary: "Designed the core of an in-house workflow engine. Node types are plugins, and flow state lives in the database, so a flow can wait for an async callback and continue on any instance."
period: "2022-11 – 2023-01"
role: "Designed the engine core"
stack: ["Java", "Spring Boot", "MySQL", "Redis", "Kafka / RocketMQ", "Design patterns"]
metrics:
  - { value: "Live", label: "in production" }
  - { value: "Dozens", label: "of business flows" }
  - { value: "10+", label: "pluggable node types" }
order: 3
kind: work
---

## Context

The finance and tax business line had many multi-step jobs: call a service, wait for a message, branch on a result, loop over periods, run SQL. Each team wrote this logic by hand. We needed one engine that runs flows from a definition.

I designed the overall engine and wrote its core: the definition model, the builder, the node model and the node lifecycle.

## Design

[![Workflow engine: builder, node lifecycle and state in the database](/diagrams/workflow-engine-en.svg)](/diagrams/workflow-engine-en.svg)

### Borrowed from MyBatis
MyBatis turns XML tags into a SQL node tree with a map from tag name to `NodeHandler`. I used the same idea: a map from node type to handler builds the flow graph from the definition.

```java
handlers.put("condition", new ConditionHandler());
handlers.put("loopEntry", new LoopEntryHandler());
handlers.put("mq",        new MqHandler());
```

Node types include condition, loop entry/exit, HTTP call, MQ send-and-wait, SQL, sub-process, period splitter, fail and end. **A new node type is one node class plus one handler.**

### One lifecycle for every node
Every node goes through `create → start → finish`. `start` runs the node's own logic; `finish` moves to the next node. The engine core does not need to know what each node does.

### State in the database, not in memory
An MQ node may wait minutes or hours for a callback. The engine does not keep anything in memory while it waits. When the callback comes, it loads the task from the database, builds the node again and calls `finish()`. So any instance can continue the flow, and a restart loses nothing.

## Result

- Live in production for the enterprise finance and tax business line, running a few dozen flows.
- Other systems built on it. For example, a risk report platform's metric engine runs its report flow asynchronously on this engine.

## What I learned

- Good open-source code is a design library. Read it, then reuse the idea, not the code.
- A small, stable core plus plugins scales better than a big core.
- For long-running flows, make the database the source of truth.
