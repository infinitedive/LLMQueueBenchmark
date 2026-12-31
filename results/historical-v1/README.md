# Historical TinyLlama run audit

**Use this archive to study measurement failure.** It does not establish the capacity of the revised server or isolate a scheduling advantage.

The original experiment used TinyLlama 1.1B Chat v1.0 on a single RTX PRO 6000 Blackwell. It requested Poisson arrivals for 90 seconds at each of seven rates, with five repeats per mode and a 64-request client limit. The client used schema 1.1.0. The [original report](../../docs/operations/ml-sys-paper-draft.md) supplies the hardware and launch context.

## What the records show

| Runtime | Runs | Recorded successes | Empty or whitespace only | With visible text |
|---|---:|---:|---:|---:|
| Fixed scheduler | 35 | 29,513 | 18,717 | 10,796 |
| Dynamic scheduler | 35 | 29,746 | 18,884 | 10,862 |
| vLLM | 35 | 29,356 | 7,040 | 22,316 |
| **Total** | **105** | **88,615** | **44,641** | **43,974** |

All 37,601 blank custom responses had zero reported completion tokens. Among the vLLM records, 7,019 had empty output and missing completion counts, and 21 had whitespace and zero completion tokens. A [subsequent controlled replay](../tinyllama-preflight/README.md) reproduced immediate EOS on the five affected custom prompts and verified chat formatting. The vLLM stop reasons remain unknown. A visible response alone also says nothing about quality.

The original client measured latency before acquiring its concurrency slot. A run could continue while work drained after the arrival horizon. In the [per-repeat data](repeats.csv), the first fixed-policy repeat at 24 offered requests/s completed 2,060 requests over 1,293.52 seconds. Its time to first chunk includes any client backlog. The raw data cannot separate that delay retrospectively.

All 105 server telemetry files held only timestamps. The workload contained eight distinct prompts across the archive. The [original configuration](protocol.json) requested 20 prompts of 128–2,048 tokens. The demo loader ignored the configured token window and used the built-in pool. The public configuration replaces the host-specific report identifier. The [revised protocol](../../docs/operations/ml-sys-report-methodology.md) calls for verifying visible output, actual prompt lengths, observed tensor sizes and steady completions.

## Reconciliation

The audit read the local request logs, summary JSON and sweep rows. It counted a blank success when `error_type` was absent or false and `output.strip()` was empty. For each run it checked request counts, recomputed successful requests per elapsed second and the latency, TTFT and TPOT p95 values, omitting missing values for each percentile. It checked the arithmetic means, threshold crossings and matched-load differences against the original tables. The figures reproduced under the original definitions.

| Evidence | Contents |
|---|---|
| [Repeat aggregates](repeats.csv) | Counts, elapsed time, telemetry coverage, full-run rates and percentiles in seconds |
| [File presence](artifact_validation.csv) | 639 historical checks, all present at audit time. Paths are relative identifiers for the original files. |
| [RQ1](rq1_mode_comparison.csv) | 21 mode and load combinations |
| [RQ2](rq2_saturation_points.csv) | Original full-run threshold classification |
| [RQ3](rq3_custom_vs_vllm_deltas.csv) | Seven dynamic minus vLLM differences |
| [Summary](mlsys_report_summary.md) | Historical generated report with an added status notice |
| [Claim ledger](../../docs/operations/ml-sys-paper-claim-ledger.md) | Map of the original claims to those tables |

Run `python results/historical-v1/verify.py` to check the published tables using the standard library. The public bundle omits request text, responses, identifiers, host addresses, absolute paths and individual telemetry samples. Independent recomputation of the per-request statistics requires the private source logs. Exact original runtime revisions and route selection remain unverified.
