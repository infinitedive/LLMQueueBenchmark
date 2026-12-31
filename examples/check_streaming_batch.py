"""Count model input rows and verify two independently completed streams.

Run with a trusted llm-scheduler-server checkout and its Python dependencies.
Example: python examples/check_streaming_batch.py ./llm-scheduler-server --expect 2
No model download, network service, API key or GPU is needed.
"""
import argparse
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import Mock


def tiny_model():
    import torch
    from tokenizers import Tokenizer, models, pre_tokenizers
    from transformers import GPT2Config, GPT2LMHeadModel, PreTrainedTokenizerFast

    torch.set_num_threads(1)
    torch.manual_seed(0)
    vocab = {"<pad>": 0, "<unk>": 1, "one": 2, "two": 3, "words": 4}
    backend = Tokenizer(models.WordLevel(vocab, unk_token="<unk>"))
    backend.pre_tokenizer = pre_tokenizers.Whitespace()
    tokenizer = PreTrainedTokenizerFast(
        tokenizer_object=backend, pad_token="<pad>", unk_token="<unk>",
        model_input_names=["input_ids", "attention_mask"],
    )
    model = GPT2LMHeadModel(GPT2Config(
        vocab_size=len(vocab), n_positions=32, n_embd=16, n_layer=1,
        n_head=2, bos_token_id=None, eos_token_id=None, pad_token_id=0,
    )).cpu().eval()
    model.name_or_path = "tiny-streaming-check"
    # Keep this small, randomly initialized model from emitting only special IDs.
    model.generation_config.suppress_tokens = [0, 1]
    return model, tokenizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path, help="Root of a trusted server checkout")
    parser.add_argument("--expect", choices=["1,1", "2"], help="Expected rows per generate call")
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--save-model", type=Path,
                        help="Create a new local toy checkpoint for the HTTP walkthrough")
    args = parser.parse_args()
    root = args.server.resolve()
    if not (root / "batching_scheduler/engine/batch_processor.py").is_file():
        parser.error("Choose the server repository root containing batching_scheduler/")
    os.environ["HF_HUB_OFFLINE"] = "1"
    sys.path.insert(0, str(root))
    from batching_scheduler.engine.batch_processor import BatchProcessor
    from batching_scheduler.schedulers.factory import SchedulerFactory
    from batching_scheduler.server.request import Request
    from batching_scheduler.utils.config import ServerConfig

    model, tokenizer = tiny_model()
    if args.save_model:
        if args.save_model.exists():
            parser.error("Choose a new checkpoint directory")
        args.save_model.mkdir(parents=True)
        model.save_pretrained(args.save_model)
        tokenizer.save_pretrained(args.save_model)
    model.to(args.device)
    print(f"Device {model.device} | random GPT-2 | output limit 3")
    # Observe the calls while running the real Transformers generation method.
    model.generate = Mock(wraps=model.generate)
    manager = SimpleNamespace(get_model=lambda: model, get_tokenizer=lambda: tokenizer)
    processor = BatchProcessor(manager)
    for policy in ("naive", "dynamic"):
        # Force a full release for both policies. This removes timer variance.
        config = ServerConfig(
            _env_file=None, device=args.device, scheduler=policy, max_batch_size=2,
            dynamic_bs_min=2, dynamic_bs_mid=2, dynamic_bs_max=2,
            dynamic_q1=2, dynamic_q2=3,
        )
        scheduler = SchedulerFactory.create_scheduler(policy, config)
        for prompt in ("one", "two words"):
            scheduler.add_request(Request(dict(prompt=prompt, max_tokens=3, stream=True)))
        requests, released = scheduler.get_batch()
        if released != 2 or len(requests) != 2:
            raise RuntimeError(f"{policy} did not release both requests together")
        model.generate.reset_mock()
        results = processor.process_batch(requests)
        if len(results) != 2 or any(r.error is not None for r in requests):
            raise RuntimeError(f"Generation failed: {[r.error for r in requests]}")
        for request, result in zip(requests, results):
            events = []
            while not request.stream_queue.empty():
                events.append(request.stream_queue.get_nowait())
            if [event.kind for event in events][-2:] != ["final", "done"]:
                raise RuntimeError("Missing stream termination")
            text = "".join(event.text for event in events if event.kind == "delta")
            if not text.strip():
                raise RuntimeError("Stream completed without visible text")
            if result["id"] != "cmpl-" + request.request_id or text != result["choices"][0]["text"]:
                raise RuntimeError("Stream does not match the request result")
        rows = [call.kwargs["input_ids"].shape[0] for call in model.generate.call_args_list]
        if any(call.kwargs["input_ids"].device.type != args.device
               for call in model.generate.call_args_list):
            raise RuntimeError("Input tensors were on the wrong device")
        print(f"{policy:7} | released {released} | generate calls {len(rows)} | rows {rows} | 2 completed streams")
        if args.expect and ",".join(map(str, rows)) != args.expect:
            raise SystemExit(f"Unexpected model batch shape for {policy}")


if __name__ == "__main__":
    main()
