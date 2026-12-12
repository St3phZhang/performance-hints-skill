# Establish enough evidence to choose

Read when no valid baseline exists, attribution is unclear, measurements conflict, or a proposed change needs verification. Reuse credible measurements already available. A design review may proceed with an explicit cost estimate.

## Establish the comparison

- Name the target: elapsed latency and its relevant percentile, throughput at a specified load, CPU per operation, allocation count/bytes, live or peak memory, code size, or build time. Keep resource cost separate from elapsed time.
- Record input size and distribution, operation mix, concurrency, object lifetime, warm/cold state, and success/error frequency. Include representative small and large cases when the mechanism depends on size.
- Use the relevant build configuration, optimization flags, and enough symbols to interpret profiles. Production tuning usually needs optimized production-like binaries; debug-only functionality needs its actual debug configuration.
- Confirm that baseline and candidate perform equivalent work and produce equivalent results. Keep hardware, runtime, configuration, data, and measurement boundaries comparable. Repetition should expose noise; do not infer a gain smaller than the experiment can resolve.

## Select an observation that can answer the question

- Use an available CPU profiler for where execution spends CPU time and a call graph or flame graph for caller structure. Profiling unfamiliar code can also reveal its dynamic architecture. The article recommends pprof for a first overview and perf for lower-level investigation; use existing project tooling rather than installing dependencies by default.
- Investigate waits separately. Low CPU utilization can accompany lock contention, I/O, scheduling, or inadequate work; a CPU profile does not account for blocked wall time. Use available contention or wait evidence when those costs are plausible.
- Distinguish allocation counts from allocated bytes and retained memory. Use allocation/heap evidence for allocation hypotheses, and hardware counters for cache misses, branch behavior, or instruction costs. A miss ratio alone does not establish bandwidth saturation or the amount of saved work.
- Add or reuse a focused microbenchmark when it materially shortens iteration or protects an important behavior. Prevent the benchmark from optimizing away the work, and include setup, destruction, cache state, or reuse according to the real question. Use supported benchmark counter reporting when useful.
- Check a representative larger workload when a microbenchmark cannot capture contention, instruction-cache pressure, memory retention, or the fraction of total runtime affected. Use specialized profiling for ML hardware questions; this skill does not supply a complete ML or distributed-system methodology.

## Falsify the hypothesis and stop

Predict what should change: fewer calls or allocations, fewer touched bytes, less waiting, or smaller generated code. Inspect that prediction alongside the target metric. An improved isolated operation can leave total latency unchanged; that is a result, not permission to claim an end-to-end gain.

Run the correctness and performance checks that address the actual risk. Keep, revise, or revert the change based on that evidence. Stop expanding tests once the decision is supported; investigate further only if remaining uncertainty could reverse it. If execution is unavailable, report the mechanism and unresolved validation, without inventing measurements.

Sources: [Measurement](https://abseil.io/fast/hints.html#measurement); [Profiling tools and tips](https://abseil.io/fast/hints.html#profiling-tools-and-tips); [Abseil benchmark counter guidance](https://abseil.io/fast/53).
