---
title: "Inference scheduling lab 001: when batching leaves capacity idle"
description: "Reproduce fixed and continuous decode batching with a deterministic Python model."
date: 2026-12-14
draft: false
cover_image: "/images/inference-scheduling-001.svg"
cover_alt: "Fixed batching leaves a slot idle while continuous batching reuses it"
cover_credit: "Systems Engineering Laboratory illustration"
tags: ["Inference", "Scheduling", "Systems engineering"]
---

## Question

Can admitting a waiting request as soon as a slot becomes free improve completion time? This lab isolates slot reuse, not GPU performance.

Two slots each emit one token per tick. Requests A, B and C arrive at ticks 0, 0 and 1 and require 8, 1 and 2 output tokens respectively. Fixed batching waits for the entire active batch to finish. Continuous batching fills free slots at the next tick boundary. Both use FIFO admission.

## Reproduce

Clone the [engineering platform repository](https://github.com/EdwinJdevops/engineering-platform) and run from its root:

```sh
cd labs/inference/001
python3 inference_scheduling_lab.py
python3 -m unittest -v inference_scheduling_lab
```

Python 3.7 or later; standard library only.

## Reference results

The original local fixture was rerun on 14 December 2026: six tests passed. These are logical ticks, not wall-clock measurements. The repository copy requires its own verification.

| Metric | Fixed | Continuous |
| --- | ---: | ---: |
| Output tokens | 11 | 11 |
| Completion tick | 10 | 8 |
| Tokens per tick | 1.1 | 1.375 |
| Mean time to first token | 3.333 | 1 |
| Mean request latency | 6 | 3.667 |

Time to first token is first completion tick minus arrival tick. Throughput uses elapsed ticks from tick zero, including initial idle time. The mixed workload yields 25% greater modeled throughput. Four simultaneous three-token requests produce identical results under both policies: six ticks and two tokens per tick.

## Exercises

Change A to 32 tokens and predict C's completion under each policy before running the code. Then use one slot and explain why the policies become equivalent. Finally, construct a workload with an idle interval and explain why the throughput denominator matters.

## Limits

The fixture omits prefill, KV cache capacity, cancellation, variable iteration costs, hardware bandwidth and scheduling overhead. It cannot establish real GPU speedup, production readiness or superiority of a particular inference engine. The next experiment should model finite cache capacity and verify admission invariants.

## Study routine

Predict the result before executing the fixture. Compare the output with the prediction, change one workload variable, and record any disagreement. Read the iteration-level scheduling discussion in Orca to compare the simplified model with a real serving design. PagedAttention is a follow-on resource for cache allocation; this fixture does not implement it.

## Further reading

- [Orca: iteration-level scheduling](https://www.usenix.org/conference/osdi22/presentation/yu)
- [PagedAttention research](https://arxiv.org/abs/2309.06180)

## Provenance

AI-assisted teaching fixture and draft. Human technical review and independent reproduction remain outstanding.
