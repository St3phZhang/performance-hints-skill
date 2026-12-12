# Case: flatten or nest a map

Use when repeated key storage, multiple lookups, or many small inner containers dominate. Both directions occur in the source; key size, reuse, and access grouping determine the choice.

## Flatten small independent groups

```text
# Two levels: outer key -> inner map -> value.
value = groups[first_key].find(second_key)

# One level: compound key -> value.
value = entries.find((first_key, second_key))
```

A compound-key map can remove inner-container metadata/allocations and one traversal. Preserve compound equality, hashing or lexicographic ordering, duplicate behavior, and missing-key semantics. The source's B-tree example also stores borrowed string keys and pointers to operation definitions instead of owned strings and copied definitions. Those are separate changes: their lifetime constraints and gains must be assessed independently. All referenced objects and key bytes must remain valid and stable for the map's use.

## Nest repeated large keys

```text
# Long path copied into every composite key.
entries[(path, numeric_subkey)] = value

# One path per group; reuse the inner map for grouped accesses.
group = groups.find_or_create(path)
group[numeric_subkey] = value
```

If a path of size `L` appears in `r` owned composite keys, storing it once avoids approximately `(r - 1) * L` payload bytes per group before accounting for container overhead. This estimate changes when strings are interned, shared, or stored as views. Grouped access can also reuse one outer lookup instead of repeatedly hashing/comparing the path.

The source reports a reverse transformation with approximately 1,000 subkeys per path and a 76% microbenchmark improvement. These numbers describe that historical input and implementation; they are not a general map-selection threshold.

## Costs that decide the direction

Flattening duplicates the first key and can make group operations awkward. Nesting adds metadata, allocation, and a second lookup, especially for many singleton groups. Ordered prefix/range queries, whole-group deletion, pointer stability, update frequency, and ownership may decide the design before raw lookup speed does. A representation change must preserve those operations or include their new costs.

Compare real distributions of first-key length, group count, entries per group, skew, and grouped versus random access. Measure construction, lookup, updates, retained bytes, and target throughput. Attribute representation, borrowing, and eliminated value copies separately where practical; keep either direction only if its workload evidence supports it.

Source: *Performance Hints*, “Unnecessarily nested maps” (snapshot lines 652–675) and the Plaque compilation example under “CLs that demonstrate multiple techniques.” Source identity: [sources.md](sources.md).
