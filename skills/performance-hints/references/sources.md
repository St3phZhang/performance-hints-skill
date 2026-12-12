# Sources and provenance

Read for attribution, a disputed claim, source coverage, or maintenance. Routine use does not require opening the article, every reference, or this source list.

## Original ideas and examples

Jeffrey Dean and Sanjay Ghemawat, *Performance Hints*, 2025, [Abseil](https://abseil.io/fast/hints.html). This is the article's suggested citation. Its scope is general performance inside one binary; distributed-system and ML-hardware optimization are outside its main coverage.

The authoritative input for this extraction is the audited complete Markdown snapshot, including expanded example code:

```text
filename: performance-hints(1).md
bytes: 176689
lines: 4347
sha256: 313a1be8e5e3d703689a2a05bb9e3f9268a20f4e3c802cc63fe2c7fbcabf78bb
```

| Snapshot location | Original section / contribution |
| --- | --- |
| 17–89 | Scope, performance-aware design, operation-count estimates, concurrency versus resource cost |
| 91–118 | Profiling, benchmark limitations, flat-profile investigation |
| 120–351 | Bulk/view APIs, precomputed arguments, synchronization contracts |
| 353–612 | Algorithmic improvements and whole-operation restructuring |
| 614–769 | Compact layout, grouping, inline storage, both map directions, arenas, arrays, bitmaps |
| 771–1036 | Allocation, reserve/resize, copies, scratch reuse and retention |
| 1038–2506 | Fast paths, hoisting, laziness, specialization, caching, compiler assistance, stats/logging |
| 2508–2950 | Inlining, template instantiations, cold paths, generated container code |
| 2952–3313 | Parallelism, locking, sharding, SIMD, false sharing, scheduling, channels, lock-free tradeoffs |
| 3315–3530 | All fourteen Protobuf tips, represented in protobuf.md |
| 3532–3925 | Named C++ containers and Status/StatusOr costs, represented in runtime-cpp.md |
| 3927–4032 | Bulk construction, processing, and work elimination |
| 4034–4262 | Nine combined examples, represented in case-combined-transformations.md |
| 4264–4347 | Further reading, suggested citation, acknowledgments |

Case files contain newly written schematic pseudocode and adapted decision rules. Internal `gtl`/`util` types and CL names are historical source evidence, not assurances of public availability. Keep source numbers attached to their workloads and dates. For example, the alarm section's headline says 271 ns while its detailed table says 281 ns; do not treat either as a current measurement or silently reconcile the inconsistency.

## Adaptations and current semantic constraints

Official sources checked on 2026-12-12. Their current pages may evolve; match APIs and guarantees to the target repository's versions. Rust and Go adapters are extensions, not claims made by the original article.

- **C++:** [Abseil containers](https://abseil.io/docs/cpp/guides/container), [B-tree design](https://abseil.io/about/design/btree), [Status contracts](https://abseil.io/docs/cpp/guides/status), [C++ draft vector capacity](https://eel.is/c++draft/vector.capacity).
- **Protobuf:** [encoding](https://protobuf.dev/programming-guides/encoding/), [proto3 semantics](https://protobuf.dev/programming-guides/proto3/), [C++ string-view APIs](https://protobuf.dev/reference/cpp/string-view/), [generated code and Cord support](https://protobuf.dev/reference/cpp/cpp-generated/), [arenas](https://protobuf.dev/reference/cpp/arenas/), [file organization](https://protobuf.dev/best-practices/1-1-1/). Public VIEW accessors do not by themselves establish aliasing during parsing; Cord field support and annotation syntax require version checks.
- **Rust ownership/initialization:** [borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html), [Vec](https://doc.rust-lang.org/std/vec/struct.Vec.html), [undefined behavior](https://doc.rust-lang.org/reference/behavior-considered-undefined.html), [type layout](https://doc.rust-lang.org/reference/type-layout.html).
- **Rust evidence:** [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html), [rustc output options](https://doc.rust-lang.org/rustc/command-line-arguments.html), [black_box](https://doc.rust-lang.org/std/hint/fn.black_box.html).
- **Go memory:** [GC guide](https://go.dev/doc/gc-guide), [language specification](https://go.dev/ref/spec), [slice retention](https://go.dev/blog/slices-intro), [sync.Pool](https://pkg.go.dev/sync#Pool).
- **Go evidence:** [test flags](https://pkg.go.dev/cmd/go#hdr-Testing_flags), [diagnostics](https://go.dev/doc/diagnostics), [compiler options](https://pkg.go.dev/cmd/compile).

## Further reading retained from the article

These are optional follow-up references, not additional material automatically loaded by this skill: [Agner Fog's C++ optimization guide](https://www.agner.org/optimize/optimizing_cpp.pdf); [Understanding Software Dynamics](https://www.oreilly.com/library/view/understanding-software-dynamics/9780137589692/); [Abseil performance tips](https://abseil.io/fast/); [Performance Matters](https://travisdowns.github.io/); [Daniel Lemire's blog](https://lemire.me/blog/); [Building Software Systems at Google talk](https://www.youtube.com/watch?v=modXC5IWTJI); [Programming Pearls](https://books.google.com/books/about/Programming_Pearls.html?id=kse_7qbWbjsC) and [More Programming Pearls](https://books.google.com/books/about/More_Programming_Pearls.html?id=a2AZAQAAIAAJ); [Hacker's Delight](https://en.wikipedia.org/wiki/Hacker%27s_Delight); [Computer Architecture: A Quantitative Approach](https://books.google.com/books/about/Computer_Architecture.html?id=cM8mDwAAQBAJ).
