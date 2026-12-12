# Amortize repeated boundaries

Read when many small calls repeatedly pay setup, validation, allocation, locking, scheduling, or decoding costs. Identify the shared boundary before increasing batch size.

## Establish the batch contract

Check whether items are available together, whether they are independent, and whether callers need immediate results. Record ordering, partial errors, cancellation, visibility, ownership, memory limits, and latency limits. A throughput improvement can increase individual waiting time or delay error reporting.

Estimate the opportunity as `scalar work ≈ N × (fixed cost + item cost)` versus `batch work ≈ ceil(N/B) × fixed cost + N × item cost`, then include collection, copying, buffering, and coordination. This model predicts an amortization opportunity, not a measured speedup.

## Apply a concrete mechanism

- Cross the API boundary once for a range and share validation/context. Permit simpler aggregate results when the existing client need is genuinely aggregate. Retain required per-item errors and partial-success semantics.
- Use whole-input algorithms where possible: bottom-up heap construction and bulk graph initialization can reduce work beyond eliminating call overhead.
- Acquire a lock once for a bounded group, such as deleting references or freeing a tree, instead of once per item. Keep a locked internal helper to avoid accidental repeated locking. Reject a batch size that increases contention or unfairness enough to defeat the saving.
- When one lookup necessarily decodes a block, retain the decoded block for later scalar lookups. This can improve the old API without changing callers. Bound cache memory, preserve lifetime and invalidation, and consider whether sparse accesses waste most of the decoded work.
- Process buffers and metadata in groups. Word-sized operations, grouped integer encodings, and SIMD comparisons can reduce per-element overhead; a batch API alone does not guarantee vectorization. Use [simd.md](simd.md) only when instruction grouping or format layout is the unresolved choice.
- Prepare storage once for the batch. Prefer one range initialization or bulk insertion over many separately written container operations when it avoids repeated setup and generated code. Avoid copying items into an intermediate batch if a view of existing storage suffices.
- Schedule batches of independent items rather than creating a task per tiny item. Execute sufficiently small work inline when task setup/context switching would dominate. Choose grain size using available CPU, bandwidth, workload balance, and completion costs.
- Buffer a pipeline when producers and consumers should overlap. An unbuffered channel is appropriate when rendezvous itself is required; replacing it changes synchronization semantics. Bound buffers and preserve backpressure.

## Falsify and stop

Measure or estimate saved boundary crossings against collection overhead, peak memory, lock hold time, and tail latency. Exercise empty, partial, unusually large, failed, and cancelled batches where those behaviors exist. Confirm that batch and scalar paths produce the same allowed outcomes.

Stop increasing the batch when fixed overhead is no longer material or the resource/latency limit binds. If the input rarely offers reuse or spare parallel capacity, keep the smaller batch or scalar path. Record the chosen threshold and what workload fact would invalidate it.

Sources: [Bulk APIs](https://abseil.io/fast/hints.html#bulk-apis); [Bulk operations](https://abseil.io/fast/hints.html#bulk-operations); [Parallelization and synchronization](https://abseil.io/fast/hints.html#parallelization-and-synchronization); [Container-operation code size](https://abseil.io/fast/hints.html#reduce-container-operations).
