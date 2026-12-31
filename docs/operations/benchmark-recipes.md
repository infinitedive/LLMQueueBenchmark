# Experiment recipes

Use [the setup guide](local-dev.md) first. Run these commands from `llm-benchmark-client/` in the client environment. Use new output directories to keep trials independent.

## Verify inputs before measuring

Start with the [eight-prompt replay](../../results/tinyllama-preflight/README.md). The managed runners verify each new prompt before measurement. The client uses the tokenizer template once in chat mode. An immediate stop, failed request or mismatch in served IDs blocks the run. A standalone endpoint without a tokenization route can use `--preflight-only` without `--verify-token-ids` to check visible responses.

## Check the pipeline without a GPU

The [two-policy CPU walkthrough](local-dev.md#run-both-policies-over-http) generates a toy checkpoint and starts both servers for you. For a quick check against an already running TinyLlama server, send eight requests in one pass.

```bash
python -m llm_bench --arrival closed --iterations 1 --workload demo \
  --max-concurrent 2 --max-tokens 16 --outdir ../report_runs/first-pass
```

Inspect the failure count and sample output locally. A completion without visible text fails. The built-in demo has eight short prompts. For a token-length test, supply a newline-delimited file and use `--workload file --workload-file prompts.txt --num-prompts 20 --min-prompt-toks 128 --max-prompt-toks 512`. Check the actual pool size, tokenizer and truncation counter.

## Sweep one running server

```bash
python -m llm_bench --arrival poisson --workload demo --num-prompts 8 \
  --seed 42 --max-concurrent 64 --max-tokens 128 --horizon-s 30 \
  --warmup-s 5 --cooldown-s 5 --window-s 1 --sweep \
  --sweep-lambdas 1 2 4 8 --sweep-repeats 2 --outdir ../report_runs/pilot
```

Check `sweep_raw.csv` for backlog at cutoff, failure counts, client wait and steady throughput. The [artifact guide](../data-models/run-artifacts.md) explains the time bases and CSV headers.

## Run the two-policy workflow

Stop any server on the selected port. The command launches local custom servers in sequence. Preview the commands first, then remove `--dry-run`. The default device is CUDA.

```bash
python -m llm_bench.cli.portfolio_run --dry-run --revision fe8a4ea1ffedaf415f4da2f062534de366a451e6 --lambdas 1 2 4 \
  --sweep-repeats 2 --horizon-s 30 --outdir-root ../report_runs/portfolio_repro
```

## Run a matrix against managed servers

Start with the [dev spec](ml-sys-report-spec.dev.json). Preview every command. A live run accepts one mode at a time. Start the matching [naive server](local-dev.md#run-a-model-server-manually) in a separate terminal before the second command.

```bash
SPEC=../docs/operations/ml-sys-report-spec.dev.json
python -m llm_bench.cli.report_matrix --spec "$SPEC" --phase all --dry-run
python -m llm_bench.cli.report_matrix --spec "$SPEC" --phase poisson --mode-id custom_naive
```

Stop the naive server, start the documented dynamic profile, and run

```bash
python -m llm_bench.cli.report_matrix --spec "$SPEC" --phase poisson --mode-id custom_dynamic
python -m llm_bench.analysis.mlsys_report --spec "$SPEC" \
  --mode custom_naive=../report_runs_dev/custom_naive \
  --mode custom_dynamic=../report_runs_dev/custom_dynamic \
  --allow-missing-vllm --require-clean-validation --outdir ../report_runs_dev/report_outputs
```

To add the managed vLLM reference, start that runtime, execute mode `vllm` and replace `--allow-missing-vllm` with `--mode vllm=../report_runs_dev/vllm`. Choose a fresh report directory. Use `--phase closed` with `custom_dynamic_closed` or `vllm_closed` for controls. Keep those controls separate from Poisson comparisons.

For the [longer protocol](ml-sys-report-spec.json) switch the spec and change `report_runs_dev` to `report_runs`. The matrix resolves spec output paths relative to `--root`, defaulting to the parent of the current working directory.

## Remote endpoints

Use a local copy of [the remote example](ml-sys-report-spec.remote.json) and replace its reserved hostname with a server you control. For SSH, forward the remote loopback port instead and use [the tunnel example](ml-sys-report-spec.ssh-tunnel.json).

```bash
ssh -N -L 127.0.0.1:8000:127.0.0.1:8000 user@your-host.example
```

Keep that session running while using the matrix client. The managed matrix checks `/health` and `/v1/models`. A standalone compatible inference endpoint without scheduler metadata can be tested with the single-server client.

Before sharing results, review the [comparison checklist](ml-sys-comparison-validity-checklist.md). Keep raw prompts, server addresses, machine-specific paths and credentials out of the published bundle.
