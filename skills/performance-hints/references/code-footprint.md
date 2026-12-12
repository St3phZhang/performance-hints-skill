# Keep repeated machine code proportionate to its value

Read when binaries, compilation/linking, instruction-cache behavior, or heavily inlined/template code matters. A faster isolated call may still make a larger application slower by expanding widely replicated code.

## Establish where code multiplies

Inspect available symbol/source-size attribution, optimized assembly, call-site count, template instantiations, and relevant instruction/cache evidence. Separate frequently executed paths from initialization, registration, error formatting, and rare growth. Large code can increase binary/memory size, compile/link time, instruction-cache pressure, and pressure on branch-prediction structures.

## Apply a measured separation

- Keep a small hot check inline and share the rare path out of line. Examples include one-byte varints, allocation/growth, string creation, and formatted fatal messages. Covering an additional case in every caller can cost more instruction space than its saved call overhead.
- Avoid temporary work on the successful path. Test status directly instead of creating an “OK” object for comparison. Defer rich status builders, formatting, and their destructors until an error actually occurs. A dedicated lightweight adapter can serve a widely used error macro while preserving its error behavior.
- Consider required cleanup carefully. The source removes cleanup of an error string immediately before guaranteed fatal termination. Apply this only where termination, lack of unwinding, and diagnostic behavior are assured; normal returns, exceptions, callbacks, and test substitutes may require cleanup.
- Inline deliberately in both directions. Tiny proven hot helpers may benefit; long functions, registration code, and rare error paths often do not. Separate slow paths or use a supported no-inline control only when the generated result justifies it. Avoid applying one rule to every function.
- Share type-independent implementation. Move bulky template constructor logic into a non-templated helper/base, and keep only necessary typed operations specialized. If independent `T`, device, and rank work need not share one routine, factor the instantiation product into separate families instead of instantiating every combination.
- Replace a template parameter with a runtime parameter when it only selects a small constant and duplicates a large body. Conversely, a few call-site-constant wrappers can shrink widely repeated argument setup. Fixed-size copies may benefit from specialization. Compare total generated code and runtime rather than assuming specialization always grows or always shrinks code.
- Move common conversions behind a shared boundary. An appropriate string-literal/character-pointer overload can centralize owning-string construction instead of emitting it in every caller. Preserve null-termination, lifetime, and overload semantics.
- Replace many separately written map/container operations with a range, table, or bulk insertion where behavior is equivalent. Repeated inline container machinery can dominate code size. Also reconsider inlining a large routine solely because it uses an inline-storage container.
- Keep logging and assertion/error paths visible in the review. Even disabled logging or rare fatal branches can affect frames and optimization. Preserve required release behavior when considering debug-only diagnostics.

## Falsify and stop

Compare relevant code bytes and actual runtime, not source-line count. Check representative call sites and error behavior; a local microbenchmark may miss application instruction-cache effects. Treat language/compiler details as conditional and use existing project tools.

Stop when size/runtime tradeoffs are clear for the stated objective. Reject out-of-lining that damages a critical frequent path more than it helps, or template restructuring that adds complexity without a meaningful reduction.

Sources: [Code size considerations and all four subsections](https://abseil.io/fast/hints.html#code-size-considerations); [Fast-path and compiler examples](https://abseil.io/fast/hints.html#avoid-unnecessary-work).
