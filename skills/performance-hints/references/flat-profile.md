# Investigate a flat profile

Read when CPU cost is spread across many small contributors or local improvements fail to explain total cost. A flat profile is a diagnostic signal, not a reason to inspect every mechanism file.

## Verify what is flat

- Confirm the profile measures the relevant workload and interval with usable symbols. Distinguish a function's own CPU time from time accumulated in its callees.
- Compare the CPU picture with elapsed time and utilization. Waiting for locks, I/O, or scheduling can dominate latency while barely appearing in CPU samples. Obtain a targeted wait/contended-lock observation if that is the unresolved question.
- Check whether costs are spread across many instances of the same activity: allocations, tiny container operations, checks, formatting, serialization, or rich error wrappers. No single function needs to dominate for a repeated mechanism to matter.

## Choose a structural lead

1. Walk upward in the dynamic call graph. Find loops that repeatedly cross an abstraction boundary, rebuild context, or invoke generic helpers. Ask whether the caller can supply the whole input once. A graph built in bulk can avoid checks and reordering otherwise repeated for each edge.
2. Reconsider required operations and data properties. An algorithmic change above the apparent hot functions can remove entire families of calls. Read [algorithm.md](algorithm.md) only if reducing operation counts or data-structure requirements is the missing decision.
3. Look for unused generality. A proven prefix pattern may not require a regular-expression engine; a bounded small state may not require a fully general container. Preserve fallback and exact matching semantics for other inputs.
4. Rank allocation sites by count as well as bytes. Removing frequent small allocations can reduce allocator or GC work, construction/destruction, and scattered memory access. The source's observation that allocations often occupy separate cache lines describes its long-running allocator workloads; do not assume every runtime behaves identically.
5. Gather a different profile only when it answers a specific question. Cache-miss, branch, instruction, allocation, or contention evidence may expose a common cost invisible in a CPU ranking.
6. Consider a sequence of small, attributable improvements when no structural change is justified. Stable microbenchmarks can resolve small effects; validate the resulting subsystem behavior instead of adding unrelated percentage claims.

## Falsify and stop

State one predicted consequence before changing code: fewer per-element checks, fewer allocations, less generic processing, or less waiting. Reject the hypothesis if those counts do not move or if the target metric remains immaterial after accounting for noise.

Stop exploring this diagnosis when one concrete candidate has known constraints and an appropriate validation method. Return to the profile only when the experiment supplies new evidence. Do not treat already-flat code as automatically efficient, and do not trade maintainability for changes with no credible cumulative effect.

Sources: [What to do when profiles are flat](https://abseil.io/fast/hints.html#what-to-do-when-profiles-are-flat); [Profiling tools and tips](https://abseil.io/fast/hints.html#profiling-tools-and-tips); [Combined changes](https://abseil.io/fast/hints.html#cls-that-demonstrate-multiple-techniques).
