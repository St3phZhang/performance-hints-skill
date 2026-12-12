# Case: keep the common path small

Use when a tiny, frequently executed operation carries uncommon error construction, allocation, logging, or retry machinery. The source's status-check helpers, return-if-error macros, and allocator paths illustrate separating common execution from expensive fallback work.

## Transformation

```text
# A small caller-visible check; inspect whether compilation keeps it small.
check_status(status):
    if status.ok():
        return
    report_failure_out_of_line(status)  # Original failure behavior.

operation(input):
    if cheap_guard_proves_fast_case(input):
        return equivalent_fast_operation(input)
    return general_operation(input)
```

This is original schematic pseudocode. The guard establishes the fast path's full preconditions. Formatting, diagnostic builders, and retry state are created only when needed. A shared out-of-line helper may reduce duplicated instructions and setup across many callers; the general path remains available for all other valid inputs.

The source avoids constructing an extra success `Status`, keeps `StatusBuilder` off successful return-if-error paths, and moves error formatting out of common checks. It also uses an immediate allocation attempt before entering a general retry helper. The same decision applies to low-probability growth paths, while code that benefits from compile-time constants may still deserve specialization.

## Costs and semantic limits

Do not remove error details, recovery, required production checks, or observable logging merely to make a profile smaller. The source contains historical `CHECK`-to-`DCHECK` and logging-removal examples; applying them requires proof that the removed production behavior is unnecessary and authorized. A debug-only check cannot establish a precondition for untrusted data.

Outlining adds a call on the cold path and can obstruct optimization. If errors, growth, or unusual inputs are common for an important workload, the branch or call may lose. Additional fast paths also consume code space and maintenance effort; cover a meaningful input fraction and retain a simple fallback. Branch-likelihood hints cannot replace a distribution measurement, and manual unrolling may increase instruction-cache pressure.

## Validation

Check both success and failure behavior, guard boundaries, zero/empty inputs, and uncommon cases. Inspect optimized call-site size and generated instructions for the specific suspected cost; source-level placement alone does not prove outlining or inlining. Compare typical and adverse input mixes, binary text size, target latency/throughput, and failure-path cost where relevant.

Historical byte counts or speedups from the article describe its builds. They support the mechanism, not a universal annotation policy or an expected improvement for this program.

Source: *Performance Hints*, “Fast paths for common cases,” “Make the compiler's job easier,” “Trim commonly inlined code,” “Inline with care,” and the GPU allocator example. Source identity: [sources.md](sources.md).
