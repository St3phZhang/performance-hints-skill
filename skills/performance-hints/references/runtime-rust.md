# Rust adaptation

Read only when a proposed transformation has unresolved Rust ownership, initialization, layout, or code-generation constraints. These are extensions of the source's mechanisms, verified against official Rust documentation; the source does not establish Rust benchmark results or recommend Rust crates.

## Borrowing and reuse

Borrowed `&[T]` and `&str` can avoid ownership transfer and copies when the consumer finishes before the owner changes or is destroyed. A returned slice into scratch storage keeps that storage borrowed: consume the slice before clearing or mutating the buffer again. Long-lived output may need ownership or a deliberate copy. Moving a value, cloning its contents, and sharing ownership have different costs and contracts; do not insert `clone()` merely to bypass a design problem. [References and borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html).

```rust
// Schematic: decode_into appends initialized elements or returns an error.
let mut scratch = Vec::with_capacity(expected);
for block in blocks {
    scratch.clear();
    decode_into(block, &mut scratch)?;
    consume(&scratch); // Must finish before the next mutation.
}
```

`Vec::clear()` drops elements but retains capacity; buffers can retain an exceptional peak. Reconstruct or shrink at an appropriate boundary if retained memory matters. `reserve(n)` requests space for `n` additional elements beyond the current length; it neither initializes them nor changes length. `resize` creates initialized elements. No fixed growth factor is guaranteed. [Vec](https://doc.rust-lang.org/std/vec/struct.Vec.html).

## Safe initialization before lower-level access

Prefer safe slice/iterator operations and `push`/`extend`; first inspect whether the compiler already removes the relevant bounds checks. `Vec::spare_capacity_mut()` exposes `MaybeUninit` storage. Calling unsafe `set_len` requires a length within capacity and initialized values in every newly included slot. A partial write or panic must not expose uninitialized values or lose required drops. Reallocation invalidates saved raw pointers. Keep any necessary unsafe optimization small, document its proof, and preserve alignment, aliasing, lifetime, and valid-value requirements. An `unsafe` block does not relax these rules. [Vec safety](https://doc.rust-lang.org/std/vec/struct.Vec.html#method.set_len); [undefined behavior](https://doc.rust-lang.org/reference/behavior-considered-undefined.html).

## Layout and specialization

Measure `size_of` and `align_of` for the actual target. Default Rust representation does not promise source-order fields. `repr(C)` follows specified layout rules but does not itself optimize size. `repr(align(N))` can separate contended data while enlarging objects; `repr(packed)` may create unaligned fields for which references are invalid. Prefer an ordinary compact representation before introducing packing. Narrow indices require checked range conversions and a policy for stale handles. [Type layout](https://doc.rust-lang.org/reference/type-layout.html).

Generic specialization and forced inlining are candidates when constants remove meaningful work; repeated instantiations can increase code footprint. Compare generated code and end-to-end behavior rather than assuming iterator syntax, indexing, a trait object, or a concrete type is inherently faster. Preserve panic and error behavior when introducing fast paths.

## Evidence and tools

Match the deployed Cargo profile, features, target, and compiler. Cargo profiles control optimization, debug information, overflow checks, LTO, and codegen units; changing them can alter both semantics and performance. Keep profile changes separate from source changes unless both form the experiment. [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html).

Use the project's benchmark harness and existing profiler. `rustc --emit=asm` / `--emit=llvm-ir` can resolve a specific code-generation question; compiler flags should match the target environment. `std::hint::black_box` is a best-effort optimization barrier for benchmarks, not evidence that a benchmark represents production. [Compiler output](https://doc.rust-lang.org/rustc/command-line-arguments.html#--emit-specifies-the-types-of-output-files-to-generate); [black_box](https://doc.rust-lang.org/std/hint/fn.black_box.html).

Validate output, failure cases, throughput/latency, allocations, retained capacity, and binary size as relevant. Stop when the ownership and measurement question is resolved; no Rust-specific tool installation is required by this page.
