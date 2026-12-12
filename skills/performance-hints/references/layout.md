# Reduce the memory touched by common operations

Read when working-set size, pointer chasing, cache misses, or bandwidth matters, or when selecting the representation of many live objects. Optimize bytes and cache lines actually accessed, not only `sizeof` in isolation.

## Establish the access pattern

Measure or estimate element counts, occupancy distribution, key sizes/repetition, hot fields, mutation by thread, and lifetime. List required ordering, stable addresses/iterators, deletion behavior, and serialization/ABI constraints. Compact storage can reduce allocator work and memory traffic for both this program and other work on the machine; shared mutable cache lines can reverse that benefit.

## Choose the representation

- **Arrange fields deliberately.** Reorder to reduce alignment padding; use smaller numeric and enum representations only when values fit. Place co-accessed hot fields together. Separate cold fields, and separate frequently written fields from hot read-only fields when writes invalidate nearby cached data. Check alignment and ABI obligations.
- **Pack only a worthwhile boundary.** Bit/byte encodings may reduce a large footprint, but add access instructions, alignment issues, and complexity. Encapsulate the representation in a well-tested module and compare the total access cost.
- **Use indices when addresses are unnecessary.** Store objects in an array and refer to them with bounded integer handles. This can shrink links and improve locality. Define invalid handles, reuse, growth, and reordering rules; indices survive array relocation only if element identity/order remains stable. Never retain raw pointers across invalidating growth.
- **Store several elements together.** Flat arrays, flat hash tables, and chunked structures can avoid an allocation per element while preserving needed operations. Evaluate relocation, occupancy, empty-container cost, iteration, and stability requirements. A vector-backed priority queue can fit a priority-only workload better than tree nodes.
- **Inline the common small case.** Choose inline capacity from the distribution and element size; every container pays for its embedded storage even when empty. Large elements or rarely used capacity can make this worse. Use a fixed array with a count only when a hard bound is established or a correct fallback exists.
- **Exploit small domains.** Use an array for bounded integer/enum keys. Use a bit vector for a bounded set; union/intersection become word-wise OR/AND. Dense IDs can support a reachability bit matrix, but its quadratic bit storage must fit. Preserve out-of-range, absent-value, population-count, and unused-tail-bit semantics.
- **Choose flat versus nested keys by repetition.** A compound key can remove inner containers, allocations, and an extra lookup. Nesting may instead share a large repeated outer key and improve grouped access. Do not duplicate a long path across many composite keys without counting its storage and hashing cost. Borrow keys only with adequate lifetime.
- **Group repeated values.** One entry per key with a collection of values can avoid repeated keys and hash nodes. Repetition counts can compact identical values while preserving multiplicity at the interface and reducing buffer flushes.

Arenas can also place related subobjects together. Read [allocation.md](allocation.md) if their lifetime, sizing, or cleanup policy remains unresolved; the representation choice alone does not establish safe arena ownership.

## Falsify and stop

Compare representative occupancy, total live/peak bytes, touched cache lines or relevant counters, and the target operation. Include update and destruction costs when they matter. Verify bounds, invalidation, identity, and concurrent access. Reject packing or extra inline capacity if reduced footprint is offset by access cost, stack pressure, or false sharing. Stop once the chosen representation and its invalidation/size limits are explicit.

Sources: [Better memory representation and its subsections](https://abseil.io/fast/hints.html#better-memory-representation); [False sharing](https://abseil.io/fast/hints.html#reduce-false-sharing); [Combined allocator, combiner, and alarm examples](https://abseil.io/fast/hints.html#cls-that-demonstrate-multiple-techniques).
