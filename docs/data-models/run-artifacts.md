# Run, sweep and comparison artifacts

The client writes a single run to `runs/<run_id>/` or a sweep to `sweep_runs/`. Set `--outdir` to choose a fresh directory. Start with `summary.json` for a run and `sweep_raw.csv` for a sweep.

## Single run · schema 2.0

| File | Contents |
|---|---|
| `requests.jsonl` and `requests.csv` | One [request record](requestrecord.md) per request, including failures, in the same order |
| `summary.json` | Run controls, versions, seed, actual prompt count, `prompt_pool_sha256`, token sources, counts, latency, throughput, drain and telemetry availability |
| `summary.md` and `plots/` | Readable summary and links to the plots generated for this run. Plots are optional |
| `throughput_latency_timeseries.csv` | Nonempty windows of successful completions in the steady interval. May contain only a header |
| `per_bin_summary.csv` | Successful requests grouped by prompt length, when prompt token counts are available |
| `server_metrics_timeseries.csv` | Relative sample time `t` and labeled [server series](telemetry-schema.md) when measurements are available |

## Prompt preflight

`preflight.json` records the distinct input count, failed count, per-input digests, ID verification status, errors, finish reasons and usage. The preflight-only command writes this file without starting measurements. Failed probes leave diagnostics and stop the run. In a sweep the client reuses checks for repeated inputs within that server process. Probe traffic warms the model and stays outside the measured window, request tables and counter deltas.

`summary.json` includes `prompt_format`, `temperature`, `add_special_tokens` and whether preflight and token verification were enabled. When a tokenizer is used, inspect `tokenizer_revision`, `input_ids_sha256` and `rendered_prompt_tokens`. A template digest identifies the chat format. The requested revision may be absent for local paths. Preserve the actual model revision independently.

## Poisson sweep

Each `lambda{rate}_rep{repeat}/` directory contains one run, for example `lambda2.0_rep0/`. Managed workflows also record the mode configuration in `experiment.json` at the mode root.

- `sweep_raw.csv` has one row per rate and repeat. Compare `steady_req_per_s`, `steady_lat_p95` and `steady_ttft_p95` with `outstanding_at_cutoff`, `drain_s` and `client_wait_p95`. The full-run rate `throughput_req_per_s` includes drain time.
- `sweep_summary.csv` groups by `lambda_rps`. Read its two header rows with `pd.read_csv(path, header=[0, 1])`. Means and sample standard deviations summarize repeat measurements, including per-run percentiles.
- `capacity_curve.png` shows full-run throughput and p95 latency unless plots are disabled. The [comparison validator](../principles/artifact-contract.md) requires this image and each run’s prompt-bin table.

## Comparison report

`mlsys_report` writes `artifact_validation.csv` before comparison. A completed report includes `mlsys_report_summary.md`, `rq1_mode_comparison.csv`, `rq2_saturation_points.csv`, `rq3_custom_vs_vllm_deltas.csv` and `batch_execution.csv`. The RQ3 table has only a header when vLLM is explicitly omitted.

`batch_execution.csv` has one row per custom mode, rate and repeat. It pairs request and failure counts with first-to-last scrape deltas for `release_count`, `released_requests`, `generate_calls`, `tensor_rows` and `prompt_truncations`. These deltas include warmup and drain. Use an isolated server and compare only rows with `coverage=complete`.

Divide `released_requests` by `release_count` for requests per scheduler release. Divide `tensor_rows` by `generate_calls` for rows per model call.

[Metric definitions](../principles/metrics-semantics.md) · [Comparison protocol](../operations/ml-sys-report-methodology.md)
