"""Reconcile the published historical aggregates without model or network access."""
import csv
from math import isclose
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).parent
RATES = (1, 2, 4, 8, 12, 16, 24)
MODES = ("custom_naive", "custom_dynamic", "vllm")
MEASURES = ("throughput_req_per_s", "lat_p95", "ttft_p95", "tpot_p95")


def table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def equal(a, b):
    require(isclose(float(a), float(b), rel_tol=1e-8, abs_tol=1e-10), f"{a} differs from {b}")


def main():
    rows = table("repeats.csv")
    checks = table("artifact_validation.csv")
    expected = {(m, r, i) for m in MODES for r in RATES for i in range(5)}
    observed = {(v["mode_id"], int(v["lambda_rps"]), int(v["repeat"])) for v in rows}
    require(expected == observed and len(rows) == len(expected), "Incomplete or duplicate run")
    require(len(checks) == 639 and all(c["exists"] == "True" for c in checks), "Presence ledger")
    for v in rows:
        equal(int(v["requests_ok"]) / float(v["wall_seconds"]), v["throughput_req_per_s"])
        require(0 <= int(v["blank_successes"]) <= int(v["requests_ok"]) == int(v["requests_total"]),
                "Success accounting")
        require(int(v["telemetry_columns_excluding_time"]) == 0, "Telemetry coverage changed")
    require(sum(int(r["requests_ok"]) for r in rows) == 88615, "Success total")
    require(sum(int(r["blank_successes"]) for r in rows) == 44641, "Blank total")

    data = {}
    for mode in MODES:
        for rate in RATES:
            group = [v for v in rows if v["mode_id"] == mode and int(v["lambda_rps"]) == rate]
            data[mode, rate] = {k: mean(float(v[k]) for v in group) for k in MEASURES}

    rq1 = table("rq1_mode_comparison.csv")
    rq2 = table("rq2_saturation_points.csv")
    rq3 = table("rq3_custom_vs_vllm_deltas.csv")
    require(len(rq1) == len(data) and
            {(r["mode_id"], float(r["lambda_rps"])) for r in rq1} == set(data), "RQ1 grid")
    require(len(rq2) == 3 and {r["mode_id"] for r in rq2} == set(MODES), "RQ2 grid")
    require(len(rq3) == 7 and {float(r["lambda_rps"]) for r in rq3} == set(RATES), "RQ3 grid")
    for r in rq1:
        for key in MEASURES:
            equal(data[r["mode_id"], float(r["lambda_rps"])][key], r[key + "_mean"])
    for r in rq2:
        mode = r["mode_id"]
        for previous, rate in zip(RATES, RATES[1:]):
            point = data[mode, rate]
            ratio = point["throughput_req_per_s"] / rate
            growth = point["lat_p95"] / data[mode, previous]["lat_p95"]
            if ratio <= 0.8 and growth >= 1.2:
                require(r["status"] == "detected", "RQ2 status")
                equal(rate, r["saturation_lambda_rps"])
                equal(ratio, r["throughput_ratio_at_saturation"])
                equal(growth, r["latency_growth_ratio_at_saturation"])
                break
        else:
            require(r["status"] == "not_detected_in_grid", "RQ2 status")
    for r in rq3:
        rate = float(r["lambda_rps"])
        for key in MEASURES:
            a, b = data["custom_dynamic", rate][key], data["vllm", rate][key]
            equal(a, r["custom_" + key + "_mean"])
            equal(b, r["vllm_" + key + "_mean"])
            suffix = "" if key == "throughput_req_per_s" else "_s"
            equal(a - b, r["delta_" + key + suffix])
    print("Verified 105 repeats, 21 mode/load means, 3 classifications and 7 matched deltas.")


if __name__ == "__main__":
    main()
