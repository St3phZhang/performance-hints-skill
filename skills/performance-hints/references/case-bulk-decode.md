# Case: reuse a block decode behind a scalar API

Use when a scalar lookup repeatedly decodes a compressed block or its prefix, while nearby calls request entries from the same block. The source's lexicon example preserves scalar callers and caches the reconstructed strings.

## Transformation

```text
lookup(block_id, position):
    key = (data_version, block_id)
    if cache lacks key:
        temporary = decode_block_completely(block_id)
        if decoding failed:
            return the required error
        publish_complete_entry(cache, key, temporary)
    return copy_or_borrow(cache[key][position])
```

This original pseudocode abstracts the API and ownership contract. Never publish a partially decoded result. Validate the position and compressed lengths before access. Prefix-compressed strings require the preceding decoded prefix to stay valid while reconstructing the next entry. The source uses an internal uninitialized-string-resize helper; do not reproduce it using writes beyond a public container's initialized size.

With repeated accesses, total work can move from many overlapping decodes toward one decode plus cheap lookups and result delivery. A direct bulk API can be better when callers already have a batch: it makes amortization and ownership explicit without an implicit persistent cache. Neither form removes the cost of copying a returned string when the caller requires ownership.

## When the direction reverses

Sparse one-off access may decode unused entries and retain many strings. Consider no cache, a bounded cache, incremental decoding, or a caller-scoped decoded block. Count cache metadata, peak decoded size, eviction, and duplicate copies. A cache of views needs backing storage whose lifetime and immutability match the entry; returned views also need a clear eviction/mutation contract.

If data changes, include versioning or correct invalidation. Mutable caches inside logically read-only methods still need a concurrency design; locking can erase the saved decode cost. Thread-local caches trade contention for duplicated memory.

Decoding a full block can detect malformed data beyond a requested prefix earlier than the old scalar path. Preserve the intended validation and error timing, or make an authorized contract change. Do not silently turn previously deferred errors into a different result.

## Validation

Measure decode calls, bytes decoded per requested entry, allocations, cache hit distribution, retained memory, throughput, and miss latency. Exercise repeated same-block access, random blocks, eviction, changed data, boundary positions, and malformed blocks. Use the end-to-end access sequence; a benchmark of repeated hits alone cannot justify caching.

Source: *Performance Hints*, “Bulk APIs,” especially “Cache block decode results for use in future calls,” snapshot lines 223–278. Source identity: [sources.md](sources.md).
