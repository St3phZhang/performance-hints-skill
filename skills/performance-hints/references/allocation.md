# Allocate less and reuse within a valid lifetime

Read when allocation count, construction, destruction, initialization, or GC work matters. Use this page for lifecycle decisions; use layout evidence to choose the underlying container representation.

## Establish the lifetime and cost

Identify who owns the object, how long it is needed, whether it escapes, and whether calls overlap. Count allocations and initialized/destroyed elements as well as bytes. Allocation cost includes allocator work, object initialization/destruction, and potentially scattered cache lines. Some GC runtimes place consecutive objects contiguously; do not assume one cache line per allocation universally.

## Apply a lifecycle change

- **Avoid creating a redundant object.** Share an immutable empty/default object or a static zero buffer when semantics permit. Keep a correct fallback for larger data and prevent mutation of shared storage. Prefer scope-bound stack storage when lifetime and bounded size fit; large stack frames can be worse than a heap allocation.
- **Pre-size once.** Reserve a known or credible expected capacity before repeated insertion. Never request exactly one more unit of capacity on every append: defeating geometric growth can produce quadratic work. Avoid gross over-allocation for uncommon sizes.
- **Distinguish capacity from initialized length.** Resize when actual elements should already exist and will be filled by index. Reserve then construct/append when resize would default-construct expensive elements only to overwrite them. Access only initialized elements; an uninitialized-storage API needs explicit lifetime and write-before-read guarantees.
- **Reuse scratch objects.** Hoist a temporary container or parser object out of a loop; clear/reset the logical state and retain useful storage. Serialize repeatedly into caller-owned scratch instead of returning a fresh allocation each time. Returned views expire when the scratch is reused or reallocated. Preserve error-path reset behavior and exclusive access under reentrancy or concurrency.
- **Bound retained capacity.** Strings, vectors, protobuf objects, and pools can retain the largest allocation ever seen. Consider periodic reconstruction or a size-triggered reset after outliers when retained memory or reset costs matter. Include the multiplied footprint of per-thread scratch. Do not discard useful capacity on every iteration.
- **Reuse freed slots.** A free list of indices into an owned object array can remove repeated node allocations. Reset all live state, preserve object identity rules, and prevent stale handles from accessing a reused slot. Size growth and retained unused storage remain costs.
- **Use arenas for common lifetimes.** Group complex structures with many subobjects into an arena to amortize allocation, place related objects together, and reduce per-object cleanup where the runtime supports it. Choose a useful initial block size. Keep required resource destructors/cleanup, and verify actual library behavior; an arena does not automatically own every referenced allocation.
- **Match initialization to demand.** Initialize only the active prefix or a realistic initial pool, then grow when required. Putting short-lived objects in a long-lived arena or eagerly clearing maximum-sized buffers can erase the benefit.

## Falsify and stop

Compare allocation counts, CPU, constructor/destructor work, live/peak/retained bytes, and the relevant latency. Check stale state, escaping references, alignment, object cleanup, and concurrency. If cleanup occurs under a lock, verify destruction order before extending reuse or scope.

Stop when the saved lifecycle work is material and retained memory is bounded for the intended workload. Reject reuse that saves small allocation costs while substantially expanding lifetime, synchronization, or memory requirements.

Sources: [Reduce allocations](https://abseil.io/fast/hints.html#reduce-allocations); [Arenas](https://abseil.io/fast/hints.html#arenas); [Deferred initialization](https://abseil.io/fast/hints.html#defer-expensive-computation); [Combined allocator and index-serving examples](https://abseil.io/fast/hints.html#cls-that-demonstrate-multiple-techniques).
