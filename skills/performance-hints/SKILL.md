---
name: performance-hints
description: Performance design, review, and measured optimization using Jeff Dean and Sanjay Ghemawat's Performance Hints. Use when explicitly requested to investigate CPU, latency, throughput, allocation, memory layout, code size, or synchronization costs. Select guidance from evidence and validate against the actual workload.
---

# Performance Hints

## Choose the work

Identify the target workload, success metric, constraints, and required semantics from the request and existing project artifacts. Distinguish hot paths, initialization, tests, and reusable libraries. Cover general single-process performance; investigate distributed or accelerator bottlenecks with the relevant domain methods.

- **Design / review:** estimate operation counts, bytes, frequency, and lifetime. Prefer a cheaper implementation when clarity and complexity remain comparable. Deliver a choice, its conditions, and unresolved measurements. Profiling is not a prerequisite for every design decision.
- **Measured optimization:** reuse a valid baseline, select an evidence-backed hypothesis, perform an attributable change, check correctness and the target workload, then retain, revise, or revert that change. Check environment, build, input distribution, and resource constraints before reusing measurements.
- Separate predictions, historical examples, and measurements from this task. Never transfer a historical speedup or latency constant to the current machine. When measurement is unavailable, complete useful authorized work and label the unverified result.

## Read only for the next decision

Before opening a reference, identify the observation, the unresolved question, and what the reference will change. Start with one primary card; add others only for a specific dependency or new evidence. This is a soft reading discipline, not an enforced file limit.

Keep constraints with the mechanism. Do not skip necessary ownership, concurrency, error, compatibility, or memory-bound checks to meet a reading budget. Reuse guidance already present and still valid; reread after missing context or a relevant update.

Stop reading when a candidate, its applicability conditions, and a validation method are clear. Act, then let the result decide the next read. Do not enumerate every technique, read all language notes, or traverse all examples. Existing messages cannot be unloaded by these instructions.

## Route by the current question

A source symbol or one counter is a clue, not proof of a bottleneck.

| Observation or decision | Read |
| --- | --- |
| Compare designs, frequency, operation costs, or plausible benefit | [Estimation](references/estimation.md) |
| Missing baseline, noisy result, benchmark mismatch, or validation scope | [Measurement](references/measurement.md) |
| Flat CPU profile or no local hotspot explaining total cost | [Flat profiles](references/flat-profile.md) |
| Interface requirements constrain representation, ownership, or synchronization | [API contracts](references/api-contracts.md) |
| Excess work, repeated traversal, scaling, or unnecessarily strong data structures | [Algorithms](references/algorithm.md) |
| Repeated boundary, lock, setup, or tiny-task overhead | [Batching](references/batching.md) |
| Large working set, indirection, locality, or bytes touched | [Data layout](references/layout.md) |
| Allocation, initialization, destruction, GC, or temporary reuse | [Allocation](references/allocation.md) |
| Copies, views, ownership transitions, or intermediate representations | [Copying](references/copy.md) |
| Repeated calculation, eager work, caching, specialization, or compiler visibility | [Repeated work](references/redundant-work.md) |
| Inlining, instruction footprint, templates, or binary size | [Code footprint](references/code-footprint.md) |
| Waiting, contention, shared writes, poor scaling, or scheduling overhead | [Synchronization](references/synchronization.md) |
| Regular data-parallel work, vectorization, or grouped encoding | [SIMD](references/simd.md) |
| Statistics, logging, tracing, or instrumentation costs | [Observability](references/observability.md) |
| Protobuf construction, traversal, parsing, or internal representation | [Protobuf](references/protobuf.md) |

Low CPU usage does not establish spare useful parallelism. A flat profile calls for targeted investigation, not every optimization card. Revisit higher-level work and representation when a local change has little plausible impact.

## Load a specific supplement only when needed

Resolve an implementation question in the affected language, not every language in the repository:

- [C++](references/runtime-cpp.md): containers, ownership, stability, status handling, and source-specific internal types.
- [Rust](references/runtime-rust.md): borrowing, capacity, layout, and compiler/runtime differences.
- [Go](references/runtime-go.md): allocation, object retention, GC, and synchronization differences.

Open one case only when the mechanism still cannot be mapped to the current code:

- [Scratch reuse](references/case-scratch-reuse.md): repeated temporary construction and retained capacity.
- [Nested maps](references/case-nested-map.md): compound keys versus grouped large-key reuse.
- [Bulk decode](references/case-bulk-decode.md): repeated block decoding and bounded result reuse.
- [Small containers](references/case-small-containers.md): size distributions and inline-storage tradeoffs.
- [Hot/cold paths](references/case-hot-cold-path.md): common-case work versus instruction footprint.
- [Combined changes](references/case-combined-transformations.md): interacting mechanisms and attribution.

Use [Sources](references/sources.md) only to verify provenance, scope, or an extension. The original article and repository audit are not required startup reading.

## Execute and close the loop

Keep raw profiles and benchmark logs in task artifacts; initially inspect relevant metrics, variation, environment, and enough call structure to explain coverage. Include regressions and failed runs. Expand a stack, event, distribution, or assembly region only for a concrete question; a top-functions list alone may hide flat or waiting-heavy costs.

Preserve the task's invariants and user-authorized scope. Use suitable existing correctness checks and add targeted checks only for a concrete uncovered risk. Confirm local improvements against the requested workload; do not widen testing without a reason.

For independent deep investigations, delegate a minimal task package when useful. Return conclusions, evidence paths, conditions, and uncertainty. Do not run competing benchmarks on shared hardware. For long work, keep a short task-local record of workload, baseline, hypothesis, evidence, decision, and next action; do not put project state in this skill.

Report the evidence, proposed or actual change, validation conditions, measured tradeoffs, and remaining uncertainty. Stop a direction when the goal is met, evidence refutes it, or its cost is unjustified. Continue necessary authorized work without redundant approval requests.
