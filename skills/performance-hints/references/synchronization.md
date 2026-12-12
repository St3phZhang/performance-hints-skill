# Reduce waiting and coordination without changing the concurrency contract

Read when lock contention, blocking, scheduling, false sharing, or poor multicore scaling is implicated. Low CPU utilization alone does not identify the cause or justify more threads.

## Establish the contention pattern

Identify shared invariants, owners, read/write frequency, lock hold/wait time, task size, available cores, bandwidth use, and load skew. Include wall time and total CPU. Distinguish serialized work from I/O waits, insufficient work, and memory-bandwidth saturation.

## Apply a targeted change

- **Parallelize independent work in batches.** Partition substantial items, schedule them on an existing suitable executor, wait for completion, then collect results/errors. Include scheduling, joining, imbalance, and memory costs. Preserve result/error ordering, cancellation behavior, and captured-data lifetimes; do not return an error while unowned tasks still access local state. Extra threads may hurt without spare cores or bandwidth.
- **Run tiny work inline.** Avoid dispatch/context-switch overhead when the operation is cheaper than coordination. Derive thresholds from workload size and resource use; do not copy the source's historical byte threshold as a universal rule.
- **Amortize lock acquisition.** Lock once for a bounded group or recursive tree operation and use an internal locked helper. Keep the external synchronization contract explicit. Larger batches are useful only while they do not introduce worse contention or unfairness.
- **Shorten the protected work.** Move RPCs, file access, expensive computation, and unnecessary allocation outside the lock. Snapshot or claim the necessary state under protection, then perform external work with a valid consistency protocol. Precomputed node metadata and compact edge data can reduce cache/TLB traffic while holding the lock.
- **Check destructor scope.** In scope-based locking, objects created after the guard are normally destroyed before unlock. Declare suitable temporaries before the guard or use an inner lock scope so expensive cleanup happens after unlocking. Confirm that cleanup itself does not require the lock and that moved-out state is safe to destroy.
- **Shard independent state.** Give each partition its own lock, or use an appropriate concurrent map. Keep each transaction/key in a consistent shard. Do not split invariants that require an atomic cross-shard operation without an explicit protocol. Check hot-key skew and shard memory overhead.
- **Preserve hash entropy.** Bits fixed by shard selection are no longer random inside that shard. Avoid reusing the same effective bits for internal table placement; use disjoint suitable bits or an independently mixed key/hash. A nominal rehash may be an identity-like operation, so verify actual distribution.
- **Separate independently mutated cache lines.** False sharing can occur between independent writers, or between hot mutable and nearby read-mostly data. Consider padding/alignment or field separation only with evidence. Extra alignment enlarges every object and may worsen the working set.
- **Buffer for overlap.** Use bounded buffered channels when producers and consumers should run concurrently. Unbuffered rendezvous may be required synchronization; preserve that contract, backpressure, cancellation, and shutdown behavior.
- **Prefer established lock-free abstractions.** Read-heavy, rarely modified structures may benefit, but lock-free does not mean free of coordination or universally faster. Respect the abstraction's reader protocol and memory reclamation, such as entering/leaving epochs and reclaiming retired entries. Do not replace a lock with ad hoc atomics without a complete correctness argument.

## Falsify and stop

Compare low and representative high concurrency: throughput, latency distribution, CPU, waits, context switches, memory, and relevant bandwidth/cache behavior. Exercise skew and lifecycle/error paths where the change affects them. Reject scaling that only improves an isolated test while increasing system contention or resource cost beyond the objective.

Stop when one mechanism has supported benefit and its synchronization/reclamation obligations are satisfied. Do not keep adding shards, threads, buffers, or padding after the constraint moves elsewhere.

Sources: [Parallelization and synchronization and its subsections](https://abseil.io/fast/hints.html#parallelization-and-synchronization); [Atomic-access caution linked by the source](https://abseil.io/docs/cpp/atomic_danger).
