# C++ decisions

Read when a proposed change depends on C++ ownership, container contracts, error transport, or generated code. This page preserves the source's named C++ choices; it is not a package installation list.

## Public container choices

Choose from the operations, value sizes, occupancy distribution, and stability requirements actually used. The [Abseil container guide](https://abseil.io/docs/cpp/guides/container) explicitly warns that its containers have different contracts from standard containers.

| Choice | Useful mechanism | Constraint that can reverse the decision |
| --- | --- | --- |
| `absl::flat_hash_map` / `absl::flat_hash_set` | Store entries in a flat slot array; reduce node allocations and pointer chasing relative to many standard hash containers. | Rehash invalidates element pointers, references, and iterators. Check hash/equality, ordering assumptions, occupancy, and large values. Stable pointees can be owned separately, at an allocation cost. |
| `absl::btree_map` / `absl::btree_set` | Store multiple sorted entries per node; reduce pointer overhead and cache-line visits. The source uses a B-tree for a hot ordered work queue. | Insertions/deletions can invalidate pointers and iterators. Large or expensive-to-move values weaken the benefit; preserve comparator and ordered-range semantics. See [B-tree design](https://abseil.io/about/design/btree). |
| `absl::InlinedVector<T, N>` | Keep common short vectors inside the container; avoid their backing-store allocation. | Every instance pays for inline capacity. Large `T`, excessive `N`, frequent moves, or frequent spilling can lose. Use measured length distributions. |
| Array / vector indexed by a bounded ID | Remove hashing/tree lookup for small integer or enum domains. | Validate the domain, absence representation, growth bound, and initialization cost; sparse large domains waste space. |

The source's older `hash_map`, `dense_hash_map`, and `gtl::flat_hash_map` examples illustrate representation changes. Do not infer current availability, identical semantics, or a universal speed ranking from their names. Container migration also changes iteration order; check order-sensitive output and floating-point accumulation.

## Source-specific containers

These `gtl` / `util` abstractions appear in Google's source examples. Treat them as unavailable unless the target repository provides the exact implementation. Preserve the mechanism when evaluating existing project types; do not invent a public drop-in replacement.

| Source type | Mechanism and application | Local caveat |
| --- | --- | --- |
| `util::bitmap::InlinedBitVector<N>` | Inline short bit vectors; compact bounded-ID sets; combine sets with bit operations. `FindNextSetBit` can skip unset entries instead of scanning every `std::vector<bool>` position. | Confirm the implementation's API, domain bounds, set-bit iteration, and growth behavior. Large sparse domains and oversized inline storage can lose. |
| `gtl::vector32<T>` | Compact vector metadata by restricting supported sizes to 32 bits; useful when many vector headers are live. The source changes a concrete-vector accessor to `absl::Span<const T>`. | Prove the size/capacity limit and reject overflow. Verify actual object size and compatibility; a view must not outlive its backing storage. |
| `gtl::small_map<Map>` | Store a small number of unique pairs inline, then promote to the specified backing map. | Check the small-case distribution, promotion cost, equality, invalidation, and object footprint. Frequent large maps or large entries can lose. |
| `gtl::small_ordered_set<Set, N>` | Inline a short ordered set/multiset, with a larger-container fallback; source use: listeners protected by a mutex. | Preserve ordering and duplicate semantics through promotion. Include spill cost and critical-section duration in measurement. |
| `gtl::intrusive_list<T>` | Embed links in the element, avoiding separate list nodes and an indirection compared with `std::list<T*>`. | Elements need stable addresses and valid ownership; unlink before destruction and define multi-list membership. It supplies list operations, not a set's lookup/order contract. The source's cache-line saving is representation-specific. |

## Error transport on very hot paths

`absl::Status` and `absl::StatusOr<T>` have useful error semantics but can impose success-path construction, destruction, and code-size costs. The source demonstrates four narrower choices:

- A plain integer for alignment arithmetic after nonnegativity, power-of-two alignment, and overflow bounds are established.
- A `bool` visitor for tensor iteration whose callbacks cannot fail; retain a fallible variant for other callers.
- A small result enum plus an output parameter when a finite set of outcomes fully describes an RPC helper's result.
- `.ok()` plus out-of-line error formatting, avoiding an extra success object and fast-path `StatusBuilder` work.

Preserve every meaningful failure, diagnostic requirement, and output-parameter initialization rule. Debug assertions alone cannot validate external inputs. Keep checked boundaries when a simpler internal contract is appropriate. The source reports reversal of one 14% RPC CPU regression; that is historical evidence, not a cost assigned to every `StatusOr`. See the [Status contract](https://abseil.io/docs/cpp/guides/status).

## Ownership, initialization, and compilation

Use `std::string_view`, `std::span` / `absl::Span`, and non-owning `absl::FunctionRef` for borrowed arguments when their lifetimes fit. Caller-owned scratch storage and precomputed arguments can avoid repeated work. A view does not preserve ownership; reallocation, destruction, or scratch reuse can invalidate it.

For vectors, `reserve` increases capacity without creating elements; `resize` changes the initialized element count. Never write through indexed access beyond `size()` merely because capacity exists. Reallocation can invalidate saved pointers; acquire them after capacity changes and keep the buffer stable. [C++ draft: vector capacity](https://eel.is/c++draft/vector.capacity).

Inspect optimized generated code before replacing abstractions with raw pointers, manual unrolling, or stronger inlining. Move cold allocation, destruction, and formatting out of frequently expanded paths. Share bulky non-template work, reduce irrelevant template dimensions, and batch repeated container initialization; retain specialization where constants materially improve the hot loop. Balance runtime, binary size, and build cost, and preserve aliasing, alignment, object-lifetime, overflow, and exception guarantees.

Source: *Performance Hints*, “API considerations,” “Better memory representation,” “Code size considerations,” and “C++-Specific advice.” Snapshot identity is in [sources.md](sources.md).
