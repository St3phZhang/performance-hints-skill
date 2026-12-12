# Case: reuse a scratch buffer

Use this case when allocation evidence shows the same temporary message, string, vector, or lookup table repeatedly constructed inside an enclosing operation. It adapts the source's reused protobufs and deterministic-serialization buffer.

## Transformation

```text
# Before: each iteration creates and destroys temporary storage.
for item in input:
    encoded = serialize(item)
    consume(encoded)

# After: serialize_into resets logical contents and reports failures.
scratch = Buffer()
for item in input:
    scratch.clear()
    check(serialize_into(item, scratch))
    consume_before_reuse(scratch.view())
    if scratch.capacity > retention_limit:
        scratch = Buffer()
```

This is original schematic pseudocode, not a promise about a particular serialization API. Obtain the retention limit from memory constraints and input distributions. The buffer survives the loop; each result view survives only until mutation, reallocation, or destruction. A consumer that stores the result, schedules asynchronous work, or sends it to another thread needs an ownership transfer, a separate buffer, or a copy.

For reused protobuf objects, identify whether the operation replaces old state or merges into it. Clear logical state where required, preserve parsing failures, and ensure a failed operation cannot expose stale data from an earlier iteration. In serialization code, finish writers before handing out a view and preserve requested determinism and error behavior. Give concurrent workers separate scratch or explicit ownership; a global scratch buffer introduces sharing and contention.

## When the direction reverses

One exceptional large record can leave a large buffer retained for the entire enclosing lifetime. Many worker-local buffers multiply that cost. Clearing may also perform element destruction or state-reset work, so reuse is not automatically cheap. Periodic reconstruction or size-based rejection can reduce retention at the price of more allocations. Fresh allocation can be appropriate when buffers escape, inputs are highly variable, or the enclosing lifetime is long.

## Validation

Exercise empty, typical, large, malformed, and successive differently shaped inputs. Check that views never outlive storage and old state does not leak into a new result. Compare allocations and allocated bytes per operation, reset cost, peak/live memory after outliers, and the target latency or throughput. Fewer allocations without a meaningful target improvement may not justify a more restrictive API.

Source: *Performance Hints*, “Pre-allocated/pre-computed arguments” and “Reuse temporary objects,” uploaded snapshot lines 284–314 and 946–1036. Source identity: [sources.md](sources.md).
