# Technical debt tracker

The [comparison protocol](../operations/ml-sys-report-methodology.md) describes the current measurement path. The following items remain open.

| ID | Status | Remaining work | Acceptance check |
|---|---|---|---|
| TD-001 | Candidate | Validate token counts across backends. The client now keeps missing usage null. | Compare server usage against a pinned tokenizer on unequal lengths, EOS, padding and clipped prompts. Document any differences. |
| TD-002 | Proposed | Replay saved arrival traces. Seeded Poisson repeats reproduce a schedule but dispatch can drift. | Replay a file of prompt IDs and arrival offsets, then report timing drift and missed deadlines. |
| TD-003 | Candidate | Correlate client requests, gateway responses and child operations. Current proxy tests cover stream delivery and cleanup. | Trace one request through both processes, including a retry and a disconnect, without mixing clock domains. |
| TD-004 | Proposed | Refine the fixed sweep grid near a possible capacity limit. | Record a repeatable stopping rule and validate additional points on the same grid across modes. |
| TD-005 | Proposed | Extend history queries beyond time-window selection. | Define bounded label filters and confirm compatibility with existing history consumers. |
| TD-006 | Candidate | Compare a new policy against the current fixed and queue-aware baselines. | Specify fairness criteria, scheduler deadlines and starvation tests before comparing throughput. |

Promote an item to active work once scope, ownership, success criteria and interface changes are clear. Link its implementation plan here. Keep [historical measurements](../../results/historical-v1/README.md) separate from runs using the current schema.
