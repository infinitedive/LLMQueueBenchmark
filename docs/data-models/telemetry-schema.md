# Server telemetry

The client polls the Prometheus text endpoint configured by `--metrics-url`. A sample has relative time `t` and one column per retained series, including sorted labels. The client recognizes `batching_scheduler_`, `gpu_`, `vllm_` and `vllm:` prefixes. A final sample after drain captures the last counters. A timestamp-only sample provides no metric evidence.

| Server series | Interpretation |
|---|---|
| `batching_scheduler_queue_length` | Queued requests at sampling time |
| `batching_scheduler_batch_size` | Requests released by the scheduler |
| `batching_scheduler_tensor_batch_size` | Input rows passed to a model generation call |
| `batching_scheduler_generate_calls_per_release` | Model calls associated with one release |
| `batching_scheduler_queue_time_seconds` | Admission to scheduler release |
| `batching_scheduler_service_time_seconds` | Release to generation group completion |
| `batching_scheduler_prompt_truncations_total` | Prompts clipped by the input cap |
| `batching_scheduler_gpu_memory_available` and `batching_scheduler_gpu_utilization_available` | Availability flags for the corresponding GPU gauges |

For a histogram, divide the change in `_sum` by the change in `_count` to obtain the interval mean. Require a positive count delta, complete coverage and no restart. For example, tensor rows per call use `tensor_batch_size_sum` and `tensor_batch_size_count`. A server release can split into multiple calls for different output limits. A mean of raw cumulative samples is not an interval rate.

The custom server exports queue and model observations. The managed vLLM gateway reports its own HTTP metrics. Point the client at the child’s metrics endpoint to observe vLLM internals when accessible. The client's default gateway URL does not combine these sources. GPU measurements unavailable on a CPU run remain missing. JSON, CSV, summary and history server endpoints are separate diagnostic interfaces.

[HTTP contract](../interfaces/http-api.md) · [Client timing](../principles/metrics-semantics.md)
