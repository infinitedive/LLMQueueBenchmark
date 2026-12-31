# RequestRecord · schema 2.0

The [client dataclass](https://github.com/Mentiforce-013/llm-benchmark-client/blob/590be5a81fe40c178492b18418ca37a21c4ffda4/src/llm_bench/loadgen/records.py) defines the CSV column order and JSONL row fields. Both files include failures. The `prompt` field contains the exact text submitted to the endpoint, including any rendered chat formatting. Treat raw text and error details as private inputs to analysis.

| Group | Fields |
|---|---|
| Identity | `request_id`, `run_id`, `model`, `prompt_id` |
| Workload and response | `prompt`, `output`, `finish_reason` |
| Server usage | `prompt_tokens`, `completion_tokens`, `total_tokens`, `prompt_tokens_source`, `completion_tokens_source` |
| Monotonic times in seconds | `arrival_ts`, `sent_ts`, `first_token_ts`, `completion_ts` |
| Client durations in seconds | `client_wait_s`, `ttft_s`, `total_latency_s`, `arrival_latency_s`, `tpot_s` |
| Diagnostics | `concurrency_at_arrival`, `http_status`, `error_type`, `error` |

A token source is `server_usage` or `missing`. Missing usage and timing values remain nullable. A client request ID is local. Do not assume the server uses it as its own request identifier.

See [formulas and migration notes](../principles/metrics-semantics.md) for the changed dispatch boundary and [telemetry](telemetry-schema.md) for server queue and service times.
