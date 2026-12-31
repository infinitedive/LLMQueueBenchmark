"""Reconcile the published CPU pilot aggregates using only the standard library."""
import csv
from math import isclose, isfinite
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).parent
RATES = (2, 8, 16)
CALLS = {"custom_naive": (36, 95, 129), "custom_dynamic": (43, 147, 275)}
MEASURES = ("throughput_req_per_s", "lat_p95", "ttft_p95", "tpot_p95",
            "steady_req_per_s", "steady_lat_p95", "steady_ttft_p95", "client_wait_p95",
            "arrival_latency_p95", "requests_failed", "drain_s")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def indexed(name, key, expected):
    rows = table(name)
    data = {key(row): row for row in rows}
    require(len(data) == len(rows) and set(data) == expected, f"Incomplete or duplicate grid in {name}")
    return data


def run_key(row):
    return float(row["lambda_rps"]), int(row["repeat"])


def main():
    grid = {(rate, rep) for rate in RATES for rep in (0, 1)}
    batches = indexed("batch_execution.csv", lambda r: (r["mode_id"], *run_key(r)),
                      {(mode, *point) for mode in CALLS for point in grid})
    rq1 = indexed("rq1_mode_comparison.csv", lambda r: (r["mode_id"], float(r["lambda_rps"])),
                  {(mode, rate) for mode in CALLS for rate in RATES})
    rq2 = indexed("rq2_saturation_points.csv", lambda r: r["mode_id"], set(CALLS))
    require(not table("rq3_custom_vs_vllm_deltas.csv"), "No vLLM comparisons expected")

    checks = table("artifact_validation.csv")
    require(len(checks) == len({(r["mode_id"], r["path"]) for r in checks}) == 78,
            "Expected 78 distinct artifact checks")
    require(all(r["exists"] == r["valid"] == "True" and not r["error"] for r in checks),
            "Failed artifact check")

    print("Mode             Offered/s  Steady/s  p95 TTFT ms  p95 latency ms  Rows  Calls  Rows/call")
    for mode, call_counts in CALLS.items():
        runs = indexed(mode + ".csv", run_key, grid)
        previous_latency = None
        for rate, counts, calls in zip(RATES, ((21, 23), (83, 75), (163, 154)), call_counts):
            group = [runs[rate, rep] for rep in (0, 1)]
            for rep, row in enumerate(group):
                batch = batches[mode, rate, rep]
                point = (mode, rate, rep)
                require(int(row["seed"]) == 42 + rep and batch["coverage"] == "complete", point)
                require(int(row["requests_failed"]) == int(batch["requests_failed"])
                        == int(batch["prompt_truncations"]) == 0, point)
                require(int(row["requests_total"]) == int(row["requests_ok"]) == counts[rep]
                        == int(batch["requests_total"]) == int(batch["released_requests"])
                        == int(batch["tensor_rows"]), point)
                require(0 < int(batch["release_count"]) == int(batch["generate_calls"]) <= counts[rep], point)
            require(sum(int(batches[mode, rate, rep]["generate_calls"]) for rep in (0, 1)) == calls,
                    f"Call total for {mode} at {rate}/s")

            summary = rq1[mode, rate]
            for metric in MEASURES:
                values = [float(row[metric]) for row in group]
                require(all(isfinite(v) and v >= 0 for v in values), f"Invalid {metric}")
                for suffix, statistic in (("_mean", mean), ("_std", stdev)):
                    require(isclose(statistic(values), float(summary[metric + suffix]),
                                    rel_tol=1e-8, abs_tol=1e-10), (mode, rate, metric + suffix))
            throughput = float(summary["steady_req_per_s_mean"])
            latency = float(summary["steady_lat_p95_mean"])
            ttft = float(summary["steady_ttft_p95_mean"])
            if previous_latency is not None:
                require(throughput / rate > 0.8 or latency < 1.2 * previous_latency, "Unexpected saturation")
            previous_latency = latency
            print(f"{mode:<16} {rate:>9} {throughput:>9.3f} {1000*ttft:>12.2f} {1000*latency:>15.2f}"
                  f" {sum(counts):>5} {calls:>6} {sum(counts)/calls:>10.2f}")
        require(rq2[mode]["status"] == "not_detected_in_grid", f"Unexpected status for {mode}")
        require(sum(int(row["requests_ok"]) for row in runs.values()) == 519, mode)
    print("Verified 12 runs, 1,038 successful requests, zero failures or truncations and 78 checks.")


if __name__ == "__main__":
    main()
