# Case: inline storage for short collections

Use when many short-lived collections allocate, or many small collections remain live. The source uses `absl::InlinedVector` for short instruction lists, `gtl::small_map` for small context maps, and `gtl::small_ordered_set` for listener sets.

## Transformation

```text
# Existing collection always needs external element storage.
collection = DynamicSequence()

# Candidate: inline capacity, with a correct overflow representation.
collection = SmallSequence(inline_capacity=N)
for value in input:
    collection.append(value)  # Promotes when N is exceeded.
```

`SmallSequence` is schematic pseudocode, not a named library recommendation. The mechanism avoids backing-store allocations for collections that fit, while keeping elements near the collection object. Inline storage can live in a heap-allocated parent; it does not inherently mean stack allocation.

Select `N` using the observed size distribution, live-instance count, and element size. Approximate the inline payload cost as `live_instances * N * sizeof(T)`, then account for padding, metadata, and the implementation's union/layout. Compare that footprint with avoided allocations and common data accesses. A large element type can make even a small `N` expensive. Measure empty containers and large outliers as well as the modal size.

## Preserve the required container

Small maps and ordered sets must preserve equality, duplicates, ordering, and iterator/reference contracts through promotion. Check spill allocation, element movement, and destruction costs. Under a mutex, fewer allocations may shorten critical sections; larger promotions can also worsen tail hold time. The source's `gtl` types are internal examples; verify that the target repository provides them before referring to their APIs.

If a strict small maximum is already part of the application contract, an array plus count may remove growth machinery. The source's packet-log state has a bound of four. Validate such a bound and retain explicit overflow handling; “usually four” is insufficient. A fixed array cannot silently discard excess elements.

## When the direction reverses

Prefer a smaller header or external storage when collections are often large, elements are large, objects move frequently, or most inline space stays unused across many live objects. Overflow transitions can dominate a workload near `N`. Aggressive inlining of container operations can also enlarge generated code. Removing inline storage can therefore improve cache behavior even if allocations increase.

Validate the transition at `N` and `N+1`, semantic behavior, allocation rate, parent-object size, cache-sensitive throughput, and peak/live memory. Retain the candidate only when the target workload justifies its footprint and complexity.

Source: *Performance Hints*, “Inlined storage,” the named C++ container sections, and the Google Meet logging example. Source identity: [sources.md](sources.md).
