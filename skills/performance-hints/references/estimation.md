# Estimate whether the cost matters

Read when choosing a design, reviewing new code, or deciding whether a performance tradeoff warrants implementation. Use estimates without requiring a runnable benchmark; label the result as an estimate.

## Establish the setting

- Classify the code as tests, one-time setup, recurring application work, or a reusable library. For tests, prioritize scaling and development turnaround. For application code, distinguish startup and cold paths from work repeated per request, element, or packet.
- Treat library usage as uncertain. Prefer locally efficient representations and interfaces when they preserve clarity; downstream users may be unable to change the implementation, and heavily adopted interfaces become harder to revise.
- Avoid accumulating small unnecessary costs throughout a system: they can produce a flat profile with no easy repair. Check for fixable inefficiency before accepting extra replicas or severe overprovisioning as the solution to load problems.
- Identify typical and maximum input sizes, invocation counts, object lifetimes, concurrency, and the resource or latency objective. A cheap operation repeated sufficiently often can dominate.

## Build the smallest useful model

1. Count expensive operations and bytes: allocations, initialization, comparisons, branch misses, cache/DRAM references, synchronization, compression, sequential transfers, SSD reads, disk seeks, and network round trips.
2. Multiply operation counts by approximate unit costs. Use `resource work ≈ Σ(count × unit cost)` and `transfer time ≈ bytes / effective bandwidth`. Avoid double-counting overlapping work when refining the model.
3. Track domain-specific costs too: a database point read, a service call, or a rendered page may be the useful unit. Document assumptions rather than importing historical hardware timings as current measurements.
4. Separate total work from elapsed latency. Independent operations can overlap; dependencies, queueing, limited workers, shared bandwidth, and load imbalance determine the critical path. Parallel execution can reduce latency while preserving or increasing total resource use.
5. Refine only assumptions that could change the decision. Compare plausible ranges when the exact number is unknown.

For a large sort, estimate both memory passes and `comparisons × misprediction fraction × penalty`. Cache-resident later passes may reduce memory traffic; refining that term is unnecessary if branch costs already dominate the choice. For several image reads, compare serial `count × (seek + transfer)` with concurrent reads distributed across devices. The resource work remains similar, while the slowest device and uneven assignment constrain completion time. Changing the storage medium changes both access and transfer costs.

## Validate and stop

Choose the simpler candidate when estimated differences are immaterial. Prefer a clearly cheaper equivalent when it adds little complexity. Measure or narrow the estimate before accepting consequential complexity, retained memory, compatibility changes, or additional concurrency. Do not extrapolate an example's historical speedup to a new program.

Stop reading when the estimate ranks the alternatives, exposes the dominant uncertainty, or shows that this work cannot materially affect the stated objective. Record that uncertainty for the next relevant measurement; do not turn every design review into a profiling project.

Sources: [Performance motivation](https://abseil.io/fast/hints.html#the-importance-of-thinking-about-performance); [Estimation and its two worked examples](https://abseil.io/fast/hints.html#estimation).
