# Avoid work whose result is unnecessary or already known

Read when repeated computation, generic helpers, eager initialization, or abstraction overhead matters. Name the invariant that makes work removable.

## Establish the safe boundary

Check input distribution, mutation, side effects, errors, and intermediate-state visibility. Moving work changes when it runs and fails. Preserve required validation; a checksum alone does not prove parser bounds or justify unchecked reads.

## Choose one mechanism

- **Cover a useful common case.** Use a cheap guard and a correct fallback: scan ASCII tails before generic UTF-8 processing; handle common small tensor ranks after overflow/range checks; check shrinking/in-capacity growth before constructing allocation/move transaction machinery. Broader fast paths can help, while a smaller inlined path can reduce code pressure.
- **Reject cheaply.** Maintain an encapsulated “any errors” flag before merging a whole error array, or a first-byte filter before hashing a string. Guards must have no false negatives. Skip hashing for one shard, serialization when comparing an object with itself, or rounding/rewriting a known zero when its destination is already zero.
- **Precompute stable properties.** Store node-kind bits, precomputed fingerprints, or a small table for a finite-domain transformation. Consolidate validated descriptors instead of repeatedly fully parsing them. Update derived state on every relevant mutation; count its storage and setup cost.
- **Validate at a boundary.** Check malformed input once before entering a trusted internal representation, then avoid redundant internal checks where the invariant truly holds. Keep externally observable errors and required production enforcement. Debug assertions can express proven internal invariants, but do not substitute for necessary release checks.
- **Hoist loop invariants.** Compute bounds, shape/layout metadata, virtual getters, pointers, spans, and logging configuration once when they remain valid. Keep decoder state in local variables across a loop and write it back at the required boundary, including error exits. Confirm aliasing, mutation, and side effects before hoisting.
- **Defer until used.** Compute sub-sharding only after matching the relevant operand; decode per-document positions on demand; calculate infrequent stats when requested. Initialize the active prefix or a small initial pool. Keep local document IDs during scanning and convert only requested results; expose a native-ID search operation when it avoids per-element conversion.
- **Specialize the actual requirement.** Replace prefix-only regexes with prefix comparisons. When only joining known pieces, prefer direct concatenation/appending over a general formatting parser. Format common integers/special values directly, reuse scratch, and skip escaping only when the restricted format proves it unnecessary; preserve precision/encoding with a general fallback. Compile-time tiny copy widths can avoid generic runtime-sized `memcpy`; one-dimensional cases can avoid general index conversion. Scan suffix delimiters backwards to skip a long delimiter-free prefix.
- **Cache repeated expensive results.** Reuse parsed metadata or decoded blocks using a stable key/fingerprint. Include invalidation, collision handling appropriate to correctness, retained memory, concurrency, and miss cost. Precompute the key only when its construction would otherwise consume the saving.
- **Expose useful facts to the compiler.** With evidence of poor generated code, remove unnecessary hot calls and resulting frame setup, expose equivalent defaulted lifetime operations, isolate slow paths in separate potentially tail-called functions, or use bounded internal pointers instead of repeated wrappers. Local copies of small frequently used state can clarify aliasing and improve register allocation/autovectorization. Inspect optimized code before manual unrolling; compilers often already perform the transformation. Preserve memory safety and lifetime.

## Falsify and stop

Predict fewer calls, transformations, touched bytes, or generic-path entries. Compare that prediction with target behavior across the common case, fallback, mutation, and error cases. Reject a cache with little reuse or a fast path whose checks/code size cost more than the work avoided. Stop when the invariant, fallback, and validation decision are explicit.

Sources: [Avoid unnecessary work and its subsections](https://abseil.io/fast/hints.html#avoid-unnecessary-work); [Combined changes, including local-state and deferred-ID examples](https://abseil.io/fast/hints.html#cls-that-demonstrate-multiple-techniques).
