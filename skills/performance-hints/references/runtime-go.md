# Go adaptation

Read when allocation, slice ownership, garbage collection, pooling, or goroutine behavior affects the proposed change. This is an extension of the source, grounded in official Go documentation; the original C++ examples do not establish Go speedups.

## Allocation and retention

Allocation is a compiler/runtime outcome, not something to infer from `new`, `make`, a pointer, an interface, or a closure alone. Escape analysis depends on context and compiler version. Reduce measured allocation rate and pointer-rich structures when they contribute to GC work; also measure the live heap. Less allocation can coexist with more retained memory. The GC's CPU/memory tradeoff depends on the workload and settings, so do not tune `GOGC` or memory limits before identifying the cause. [GC guide](https://go.dev/doc/gc-guide).

Use `make([]T, 0, expected)` when appending an estimated count; use `make([]T, n)` when `n` initialized elements are needed for indexed writes. Slicing and append operate on shared backing arrays until a new allocation is needed. `s[:0]` retains that storage; shortening a slice does not clear elements or transfer ownership. [Go specification](https://go.dev/ref/spec#Making_slices_maps_and_channels).

For pointer-containing elements, clear obsolete references while they are still in the accessible range, then shorten the slice. `clear` is available from Go 1.21 and zeroes elements up to the slice's length; `clear(s[:0])` clears nothing. Clear only storage owned by this operation, since aliases observe mutations. Clearing does not promise that backing storage is released. [Clear](https://go.dev/ref/spec#Clear).

A tiny surviving subslice can retain a large array. Copy the needed region when the retained memory costs more than the copy. Limiting capacity with a full slice expression does not detach the array. Outputs backed by reusable scratch must be consumed or copied before reuse, including after a channel send if the receiver continues using them. [Slice retention](https://go.dev/blog/slices-intro).

## Reuse and pooling

Start with caller-owned or worker-owned scratch. Reset logical state and cap retention after exceptional inputs. Use `sync.Pool` only for interchangeable temporary objects when cross-call reuse amortizes its overhead. The runtime may remove an item at any time; correctness must tolerate a miss. A pool is not a durable cache, bounded resource manager, or cleanup mechanism. Do not copy a pool after first use. [sync.Pool](https://pkg.go.dev/sync#Pool).

Reset borrowed objects fully, release references they should not retain, and exclude oversized buffers when appropriate. Never `Put` an object while a caller, view, or asynchronous operation still uses it. Pool concurrency safety does not make simultaneous access to an individual object safe. Measure misses, allocation rate, live memory, and latency under actual concurrency; a pool can retain too much memory or cost more than fresh allocation.

## Evidence and tools

Run the project's benchmark with representative input, repeated samples, and the intended `GOMAXPROCS`, toolchain, build tags, and GC settings. `go test -bench=... -benchmem` reports allocation statistics. CPU/allocation profiles answer execution and allocation questions; block/mutex profiles and execution traces help distinguish waiting from CPU work. Profiling can perturb execution, so collect the mode needed for the current question. [go test flags](https://pkg.go.dev/cmd/go#hdr-Testing_flags); [diagnostics](https://go.dev/doc/diagnostics).

Compiler `-m` diagnostics, passed through `go build -gcflags=-m` for the relevant package, explain optimization and escape decisions. They are evidence about that build, not a language promise. [Compiler options](https://pkg.go.dev/cmd/compile).

Bound concurrency and queued work; goroutines, channels, and batching still pay scheduling, synchronization, and retention costs. Preserve cancellation, error propagation, ordering, and ownership when restructuring a pipeline. For concurrency changes, use the project's race-checking workflow where useful and measure production performance separately from instrumented runs. A lower allocation count alone does not establish the target outcome.
