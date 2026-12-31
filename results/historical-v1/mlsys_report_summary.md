> **Historical output, schema 1.1.** Read the [audit and limitations](README.md) before interpreting this original summary. The file checks below measure presence only.

# ML Systems RQ Summary

## Artifact Validation
- Checked rows: 639
- Missing artifacts: 0

## RQ1: Batching strategy impact
Derived from `sweep_summary.csv` for each mode.

| mode_id        |   lambda_rps |   throughput_req_per_s_mean |   lat_p95_mean |   ttft_p95_mean |   tpot_p95_mean |
|:---------------|-------------:|----------------------------:|---------------:|----------------:|----------------:|
| custom_dynamic |            1 |                     1.21664 |      10.2911   |        8.82024  |      0.0122238  |
| custom_naive   |            1 |                     1.2766  |       3.74068  |        2.97283  |      0.00873925 |
| vllm           |            1 |                     1.15304 |       5.08648  |        4.76825  |      0.00604159 |
| custom_dynamic |            2 |                     2.05534 |      19.8131   |       18.1371   |      0.0330258  |
| custom_naive   |            2 |                     2.11073 |      22.0024   |       19.4456   |      0.0400349  |
| vllm           |            2 |                     2.03222 |       0.445104 |        0.162745 |      0.0060269  |
| custom_dynamic |            4 |                     1.62248 |     124.847    |      123.142    |      0.0819297  |
| custom_naive   |            4 |                     1.70783 |     122.001    |      120.754    |      0.0841934  |
| vllm           |            4 |                     3.7196  |       0.445826 |        0.160493 |      0.00555819 |
| custom_dynamic |            8 |                     1.56697 |     353.655    |      351.98     |      0.0824122  |
| custom_naive   |            8 |                     1.47827 |     402.743    |      400.369    |      0.0880642  |
| vllm           |            8 |                     7.46763 |       0.583723 |        0.257201 |      0.00641111 |
| custom_dynamic |           12 |                     1.62182 |     534.7      |      530.412    |      0.082366   |
| custom_naive   |           12 |                     1.51785 |     600.323    |      597.018    |      0.0877717  |
| vllm           |           12 |                    10.9783  |       0.54938  |        0.223709 |      0.00583916 |
| custom_dynamic |           16 |                     1.60939 |     760.643    |      754.697    |      0.0830153  |
| custom_naive   |           16 |                     1.55382 |     821.272    |      819.134    |      0.0877501  |
| vllm           |           16 |                    14.7263  |       0.706983 |        0.403595 |      0.00649121 |
| custom_dynamic |           24 |                     1.64228 |    1134.44     |     1129.49     |      0.08317    |
| custom_naive   |           24 |                     1.56913 |    1215.31     |     1210.55     |      0.0875614  |
| vllm           |           24 |                    20.7785  |       0.606221 |        0.313514 |      0.00628135 |

## RQ2: Saturation points
Detection rule: throughput ratio <= threshold and p95 latency growth >= threshold.

| mode_id        |   saturation_lambda_rps |   throughput_ratio_at_saturation |   latency_growth_ratio_at_saturation | status               |
|:---------------|------------------------:|---------------------------------:|-------------------------------------:|:---------------------|
| custom_dynamic |                       4 |                         0.40562  |                              6.30123 | detected             |
| custom_naive   |                       4 |                         0.426959 |                              5.54489 | detected             |
| vllm           |                     nan |                       nan        |                            nan       | not_detected_in_grid |

## RQ3: custom scheduler vs vLLM deltas
Positive throughput delta favors custom_dynamic over vLLM.

|   lambda_rps |   custom_throughput_req_per_s_mean |   custom_lat_p95_mean |   custom_ttft_p95_mean |   custom_tpot_p95_mean |   vllm_throughput_req_per_s_mean |   vllm_lat_p95_mean |   vllm_ttft_p95_mean |   vllm_tpot_p95_mean |   delta_throughput_req_per_s |   delta_lat_p95_s |   delta_ttft_p95_s |   delta_tpot_p95_s |
|-------------:|-----------------------------------:|----------------------:|-----------------------:|-----------------------:|---------------------------------:|--------------------:|---------------------:|---------------------:|-----------------------------:|------------------:|-------------------:|-------------------:|
|            1 |                            1.21664 |               10.2911 |                8.82024 |              0.0122238 |                          1.15304 |            5.08648  |             4.76825  |           0.00604159 |                    0.0636042 |           5.20465 |            4.05199 |         0.00618226 |
|            2 |                            2.05534 |               19.8131 |               18.1371  |              0.0330258 |                          2.03222 |            0.445104 |             0.162745 |           0.0060269  |                    0.0231196 |          19.368   |           17.9743  |         0.0269989  |
|            4 |                            1.62248 |              124.847  |              123.142   |              0.0819297 |                          3.7196  |            0.445826 |             0.160493 |           0.00555819 |                   -2.09712   |         124.401   |          122.982   |         0.0763715  |
|            8 |                            1.56697 |              353.655  |              351.98    |              0.0824122 |                          7.46763 |            0.583723 |             0.257201 |           0.00641111 |                   -5.90066   |         353.071   |          351.723   |         0.0760011  |
|           12 |                            1.62182 |              534.7    |              530.412   |              0.082366  |                         10.9783  |            0.54938  |             0.223709 |           0.00583916 |                   -9.35651   |         534.151   |          530.189   |         0.0765268  |
|           16 |                            1.60939 |              760.643  |              754.697   |              0.0830153 |                         14.7263  |            0.706983 |             0.403595 |           0.00649121 |                  -13.1169    |         759.936   |          754.294   |         0.0765241  |
|           24 |                            1.64228 |             1134.44   |             1129.49    |              0.08317   |                         20.7785  |            0.606221 |             0.313514 |           0.00628135 |                  -19.1362    |        1133.84    |         1129.18    |         0.0768887  |

## Attribution note
- Client-derived: TTFT, TPOT, total latency, req/s, tok/s.
- Server-derived: queue/batch/resource telemetry from `/metrics*` exports.
