# LLMQueueBenchmark documentation

[Workspace overview](../README.md) · [Architecture](../ARCHITECTURE.md) · [Glossary](glossary.md)

| I want to | Open |
|---|---|
| Understand the batching bug | [Two-request check](../examples/check_streaming_batch.py) and [execution path](architecture/end-to-end-flow.md) |
| Run a benchmark | [Local setup](operations/local-dev.md), [recipes](operations/benchmark-recipes.md) and [protocol](operations/ml-sys-report-methodology.md) |
| Review results | [CPU pilot and chart](../results/cpu-pilot/README.md) and [historical audit](../results/historical-v1/README.md) |
| Change the code | [Contributor guide](../AGENTS.md) and the task routes below |

## Task-Based Routes

### I am changing metrics or timing semantics

Read in this order:
1. [metrics-semantics.md](principles/metrics-semantics.md)
2. [requestrecord.md](data-models/requestrecord.md)
3. [telemetry-schema.md](data-models/telemetry-schema.md)
4. [end-to-end-flow.md](architecture/end-to-end-flow.md)

### I am changing HTTP/API behavior

Read in this order:
1. [http-api.md](interfaces/http-api.md)
2. [server.md](architecture/server.md)
3. [dependency-boundaries.md](architecture/dependency-boundaries.md)

### I am changing CLI arguments or environment variables

Read in this order:
1. [client-cli.md](interfaces/client-cli.md) or [server-cli-env.md](interfaces/server-cli-env.md)
2. [client.md](architecture/client.md) or [server.md](architecture/server.md)
3. [client-server-separation.md](principles/client-server-separation.md)

### I am changing artifact outputs, reports, or schemas

Read in this order:
1. [artifact-contract.md](principles/artifact-contract.md)
2. [run-artifacts.md](data-models/run-artifacts.md)
3. [end-to-end-flow.md](architecture/end-to-end-flow.md)

### I am changing scheduling, batching, or inference behavior

Read in this order:
1. [server.md](architecture/server.md)
2. [dependency-boundaries.md](architecture/dependency-boundaries.md)
3. [client-server-separation.md](principles/client-server-separation.md)

### I am changing load generation, arrival, or workloads

Read in this order:
1. [client.md](architecture/client.md)
2. [end-to-end-flow.md](architecture/end-to-end-flow.md)
3. [client-server-separation.md](principles/client-server-separation.md)

## Documentation Map

### Principles
- [client-server-separation.md](principles/client-server-separation.md)
- [metrics-semantics.md](principles/metrics-semantics.md)
- [artifact-contract.md](principles/artifact-contract.md)

### Interfaces
- [client-cli.md](interfaces/client-cli.md)
- [server-cli-env.md](interfaces/server-cli-env.md)
- [http-api.md](interfaces/http-api.md)

### Data Models
- [requestrecord.md](data-models/requestrecord.md)
- [run-artifacts.md](data-models/run-artifacts.md)
- [telemetry-schema.md](data-models/telemetry-schema.md)

### Architecture
- [client.md](architecture/client.md)
- [server.md](architecture/server.md)
- [end-to-end-flow.md](architecture/end-to-end-flow.md)
- [dependency-boundaries.md](architecture/dependency-boundaries.md)

### Operations
- [local-dev.md](operations/local-dev.md)
- [vllm-gpu-settings.md](operations/vllm-gpu-settings.md)
- [benchmark-recipes.md](operations/benchmark-recipes.md)
- [ml-sys-comparison-validity-checklist.md](operations/ml-sys-comparison-validity-checklist.md)
- [ml-sys-report-methodology.md](operations/ml-sys-report-methodology.md)
- [ml-sys-report-spec.json](operations/ml-sys-report-spec.json) (production matrix config)
- [ml-sys-report-spec.dev.json](operations/ml-sys-report-spec.dev.json) (dev-mode config)
- [ml-sys-report-spec.remote.json](operations/ml-sys-report-spec.remote.json) (remote endpoint matrix config)
- [ml-sys-report-spec.ssh-tunnel.json](operations/ml-sys-report-spec.ssh-tunnel.json) (SSH tunnel matrix config)
- [ml-sys-report-template.md](operations/ml-sys-report-template.md)
- [debugging-playbooks.md](operations/debugging-playbooks.md)
- [release-checklist.md](operations/release-checklist.md)

### Planning
- `plans/active/`
- [completed](plans/completed/)
- [tech-debt.md](plans/tech-debt.md)

### References
- [llm-benchmark-client-map.md](references/llm-benchmark-client-map.md)
- [llm-scheduler-server-map.md](references/llm-scheduler-server-map.md)

## Update Rules

When behavior changes:
1. Update the relevant detailed doc first (principle/interface/data model/architecture).
2. Update [AGENTS.md](../AGENTS.md) only if routing or global rules changed.
3. Update [ARCHITECTURE.md](../ARCHITECTURE.md) only if top-level domain boundaries or package layering changed.

If code and docs conflict, code is temporary source of truth until docs are corrected in the same change stream.
