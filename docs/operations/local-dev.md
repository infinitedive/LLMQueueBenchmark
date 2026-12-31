# Local walkthrough

Start with the [three checkouts](../../README.md#set-up-the-workspace). Run commands from the parent `LLMQueueBenchmark/` unless a step says otherwise. Use Python 3.11 for a consistent baseline. Installing dependencies needs internet access. The tiny model is created locally.

## Install the two environments

Use separate environments so a server dependency cannot change the client being measured.

```bash
(cd llm-scheduler-server && python -m venv .venv && .venv/bin/python -m pip install -e ".[test]")
(cd llm-benchmark-client && python -m venv .venv && .venv/bin/python -m pip install -e ".[test]")
```

In PowerShell, the equivalent commands are

```powershell
python -m venv llm-scheduler-server/.venv
./llm-scheduler-server/.venv/Scripts/python.exe -m pip install -e "./llm-scheduler-server[test]"
python -m venv llm-benchmark-client/.venv
./llm-benchmark-client/.venv/Scripts/python.exe -m pip install -e "./llm-benchmark-client[test]"
```

## Verify one batch

This check queues two different prompt lengths, forces a two-request release for each policy, counts tensor rows and verifies both terminal events. It also creates a tiny GPT-2 checkpoint for the next step. Use a new directory for `--save-model`, or omit that option when repeating the check.

```bash
source llm-scheduler-server/.venv/bin/activate
python examples/check_streaming_batch.py llm-scheduler-server --expect 2 --save-model .local/toy
deactivate
```

For PowerShell, use `. ./llm-scheduler-server/.venv/Scripts/Activate.ps1` for the activation line. Expected output for each policy includes `released 2 | generate calls 1 | rows [2] | 2 completed streams`.

To check the original server without changing the active branch, run the following in the server environment. For a CUDA-enabled PyTorch installation append `--device cuda` to either check.

```bash
git -C llm-scheduler-server worktree add --detach ../../original-streaming 5cc5597a87c4f06ab3cdef26e5eaf29700528c37
python examples/check_streaming_batch.py ../original-streaming --expect 1,1
```

## Run both policies over HTTP

This walkthrough starts one local server at a time. It checks the active runtime, scheduler and model, runs the client, stops that server and repeats for the other policy. Use a fresh output directory. The checkpoint path must be absolute because each process starts in a different directory.

```bash
cd llm-benchmark-client
source .venv/bin/activate
python -m llm_bench.cli.portfolio_run --device cpu --model "$(cd ../.local/toy && pwd)" \
  --max-tokens 3 --request-budget 3 --horizon-s 30 --lambdas 2 4 \
  --sweep-repeats 2 --outdir-root ../report_runs/smoke
```

Or in PowerShell, from the workspace root

```powershell
Set-Location llm-benchmark-client
. ./.venv/Scripts/Activate.ps1
$model = (Resolve-Path ../.local/toy).Path
python -m llm_bench.cli.portfolio_run --device cpu --model "$model" --max-tokens 3 --request-budget 3 --horizon-s 30 --lambdas 2 4 --sweep-repeats 2 --outdir-root ../report_runs/smoke
```

Look in `report_runs/smoke/report_outputs/mlsys_report_summary.md`. Expect eight run directories in total, 24 successful requests under normal conditions, 62 required file checks including eight preflight records and a `smoke_test` saturation status. The three-request budget tests data flow. It cannot establish capacity. The generated text comes from random weights.

## Run a model server manually

For real inference, activate the server environment and start one configuration from `llm-scheduler-server/`. The example uses CUDA, and may download model weights. Set `--device cpu` for CPU execution. The commands below use the revision from the benchmark specs. See the [TinyLlama prompt replay](../../results/tinyllama-preflight/README.md) for a CPU check.

```bash
REV=fe8a4ea1ffedaf415f4da2f062534de366a451e6
python -m batching_scheduler --runtime custom --scheduler naive --model-revision "$REV" --tokenizer-revision "$REV" \
  --model-name TinyLlama/TinyLlama-1.1B-Chat-v1.0 \
  --max-batch-size 32 --batch-timeout 0.1 --host 127.0.0.1 --port 8000
```

To switch to the dynamic policy, stop that server and launch the next command.

```bash
REV=fe8a4ea1ffedaf415f4da2f062534de366a451e6
python -m batching_scheduler --runtime custom --scheduler dynamic --model-revision "$REV" --tokenizer-revision "$REV" \
  --model-name TinyLlama/TinyLlama-1.1B-Chat-v1.0 --max-batch-size 32 \
  --dynamic-bs-min 2 --dynamic-bs-mid 16 --dynamic-bs-max 32 \
  --dynamic-q1 2 --dynamic-q2 16 --dynamic-timeout-min-ms 2 \
  --dynamic-timeout-mid-ms 12 --dynamic-timeout-max-ms 30 \
  --dynamic-max-wait-ms 150 --host 127.0.0.1 --port 8000
```

For the managed vLLM runtime install `python -m pip install -e ".[vllm]"` in a compatible server environment. Review [GPU settings](vllm-gpu-settings.md) before choosing a profile.

```bash
REV=fe8a4ea1ffedaf415f4da2f062534de366a451e6
python -m batching_scheduler --runtime vllm --vllm-launch-arg=--revision --vllm-launch-arg="$REV" \
  --vllm-launch-arg=--tokenizer-revision --vllm-launch-arg="$REV" --host 127.0.0.1 --port 8000 \
  --model-name TinyLlama/TinyLlama-1.1B-Chat-v1.0 --vllm-host 127.0.0.1 --vllm-port 8001 \
  --vllm-launch-arg=--dtype --vllm-launch-arg=half
```

Verify `curl -fsS http://127.0.0.1:8000/health`, `/v1/models` and `/metrics`. Continue with the [experiment recipes](benchmark-recipes.md). If the default port is busy, select a free port consistently in the server, client and spec. The managed workflow also accepts `--port`.
