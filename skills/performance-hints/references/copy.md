# Move fewer bytes across ownership boundaries

Read when copies, moves, serialization, conversions, or intermediate representations consume meaningful work. Count actual bytes and allocations; a function named `move`, a view API, or a rope-like representation does not prove that copying disappeared.

## Establish what must be owned

Identify source lifetime, consumer lifetime, mutability, aliasing, asynchronous use, and container invalidation. Determine whether the callee must retain data or only inspect it. Check the runtime/library's actual move and allocation behavior, especially across allocator or arena domains.

## Apply a concrete change

- Transfer ownership with a move when the previous owner no longer needs the value and the type supports an effective move. Do not assume a syntactic move avoids deep work. Preserve cleanup and behavior of any later use of the source.
- Pass non-owning string, array, and callable views for synchronous borrowing when ownership need not change. This also avoids forcing callers to construct a particular container. Keep an owner or make a necessary copy when the data must outlive the call.
- In transient maps or selections, store pointers or indices to existing large objects instead of copying them. Keep the source alive and prevent relocation/mutation that invalidates those references. Borrowed keys require the same care as borrowed values.
- Sort a permutation of indices or references when sorting large payloads would move substantial data. Account for the later indirection and access order. Preserve the required stable ordering and identity associations.
- Replace a stable sort with an unstable sort only when stability is unnecessary or an explicit tie-breaker reproduces the required order. The source's example adds a payload-offset tie-breaker; it does not justify discarding stable semantics generally.
- Remove intermediate buffers or representation round trips. Receive/decode directly into the eventual owner where supported, or append to the output representation the next stage already needs. A string can be a better scratch representation than a rope/Cord for small content; choose from actual size and access patterns.
- Reuse output scratch across calls to avoid allocation and repeated serialization-buffer construction. Document that a returned view is invalidated on subsequent reuse. Initialize only the bytes that are necessary and legal for the consumer.
- Avoid copying to perform a comparison or simple query. An identity check may skip serialization/fingerprinting altogether; a query expressed in native local IDs may avoid materializing global IDs for every element.

## Falsify and stop

Track bytes copied/moved, temporary allocations, CPU, and target latency. Verify lifetime, aliasing, mutation visibility, ordering, and error behavior. Check that fewer copies did not create more pointer chasing, retained backing storage, or synchronization.

Stop when the ownership boundary is explicit and the remaining copies serve a required lifetime or representation. Do not force zero-copy designs that complicate ownership without material benefit. Read [api-contracts.md](api-contracts.md) only if callers need a changed ownership/view contract; the implementation alone cannot establish that contract.

Sources: [Avoid copying when possible](https://abseil.io/fast/hints.html#avoid-copying-when-possible); [View types](https://abseil.io/fast/hints.html#view-types); [Reuse temporary objects](https://abseil.io/fast/hints.html#reuse-temporary-objects); [Combined compiler and index-serving changes](https://abseil.io/fast/hints.html#cls-that-demonstrate-multiple-techniques).
