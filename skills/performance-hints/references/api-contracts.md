# Preserve room to improve behind the API

Read when designing a library, changing signatures or representations, or finding that a public contract forces expensive work. Resolve contract requirements before choosing a faster implementation.

## Establish the required promises

Identify ownership and lifetime, ordering, iterator/pointer stability, error detail, partial-success behavior, synchronization, and caller-supplied information. Distinguish promises clients rely on from accidental properties of the current implementation. Extra features constrain future implementations and may charge every caller for uncommon needs.

Keep substantial implementation freedom behind a narrow, useful interface. For example, an unnecessary stability guarantee may require separate allocations per element and prevent a flat representation. Preserve existing guarantees unless the task authorizes a compatible migration or explicit contract change.

## Choose the appropriate interface

- **Bulk operations:** expose a range when the implementation can share validation, setup, allocation, locking, or a better whole-input algorithm. Specify ordering, aliasing, atomicity, error aggregation, and what happens after a failure. A bulk lookup that only needs “all found” may return a boolean if clients do not require individual error information. Do not silently reduce an existing error contract.
- **Views:** accept borrowed strings, spans/slices, or non-owning callable views when ownership is retained by the caller. This avoids mandatory copies and lets callers choose their own storage, including inline containers. Specify whether the view is retained. Never let a view outlive its owner or survive invalidating mutation; asynchronous retention needs an appropriate owner or copy.
- **Caller-owned scratch:** permit frequent callers to supply reusable output or temporary storage. Define reset behavior, exclusivity, reentrancy, and the lifetime of returned views. Offer a convenient owning path when callers cannot safely manage scratch storage.
- **Precomputed context:** accept an already-available timestamp, hash, validated descriptor, shape/layout information, or other invariant instead of recomputing it below the boundary. Define consistency and validity duration. Avoid letting a cheap parameter bypass required validation or become stale after mutation.
- **Thread compatibility:** prefer external synchronization for general-purpose types when most callers do not need concurrent access or already hold the relevant lock. Confirm all access paths before removing internal locking. When typical use requires synchronization, encapsulate it inside a thread-safe type so its implementation can later use sharding or another mechanism without changing clients.
- **Narrow hot callbacks:** use a simple result where the real contract is simple. Repeated construction/destruction of rich status objects can matter in per-element iteration; retain richer errors where they carry needed information.

When callers cannot adopt a new bulk API, the existing scalar interface may decode or compute a block internally and cache its results. Account for retained memory, invalidation, and concurrent access; changing the public API is not always necessary.

## Validate and stop

Check representative call sites and incompatible usage before implementing. Validate lifetime, error paths, ordering, and concurrency as well as call counts and resource costs. In design review, document the expected mechanism and contract assumptions without requiring a profiler. Stop when the interface permits the intended optimization and its obligations are explicit; do not add speculative options unrelated to current needs.

Sources: [API considerations, including bulk APIs, views, precomputed arguments, and thread compatibility](https://abseil.io/fast/hints.html#api-considerations); [Combined shape-iteration examples](https://abseil.io/fast/hints.html#cls-that-demonstrate-multiple-techniques).
