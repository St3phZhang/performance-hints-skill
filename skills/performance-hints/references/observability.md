# Keep observation costs proportional to their value

Read when logging, clocks, counters, histograms, tracing, or diagnostic checks occur per hot event. Establish which information is operationally required before changing its frequency or availability.

## Establish cost and purpose

Identify users of each statistic/log, whether exact counts or rare events matter, and the required observation interval. Count work even when a log is disabled: level checks can require loads/comparisons, and the presence of logging/error code can inhibit optimization or enlarge stack frames and generated code. Rich rolling statistics can cost far more than the event they observe; even a simple atomic counter is not free.

## Choose a lower-cost observation

- Remove unused statistics or logs when the task's behavior/observability requirements allow it. Keep a practical diagnostic path where it remains necessary. Do not silently remove required production alarms, audit records, failure enforcement, or externally consumed metrics.
- Compute an infrequently requested aggregate on demand instead of maintaining it on every allocation or update. Preserve consistency and define whether values represent a current snapshot or a historical window; these are different contracts.
- Sample expensive per-event properties and histogram updates. Choose the population, selection rule, and rate from the required precision and event coverage. Reducing a sampling rate is useful only while the result remains fit for its users. Preserve weighting/count semantics and consider periodic-input bias and rare-event visibility.
- Make the decision cheap enough for every event. A power-of-two sampling period can simplify a counter/modulus check, but inspect actual generated code and validate representativeness. Do not add expensive random generation or synchronization without accounting for it.
- Sample the expensive clock reads and downstream statistics together. Reading thread CPU time only for sampled events while still updating every execution histogram can leave much of the cost intact. Distinguish wall time from CPU time rather than substituting one for the other.
- Keep measurement overhead out of the interval when that matches the intended metric: the source reads sampled thread-CPU information before starting the wall-time measurement. Decide deliberately where start/end reads and sampling work belong; otherwise instrumentation can pollute the result it reports.
- Hoist logging-enabled checks out of nested loops or pass an already-computed decision to helpers. Define the interval over which a configuration snapshot is acceptable; repeatedly changing logging configuration may require a different contract. Avoid formatting arguments until the log will actually be emitted.
- Use a build's existing debug-only or compile-time stripping mechanism for optional hot diagnostics when production requirements permit it. Constant-level specializations and out-of-line slow logging paths may reduce call-site code. Replacing a fatal/release check with a debug assertion changes behavior and requires a proven internal invariant plus a compatible failure policy.

## Falsify and stop

Measure disabled and enabled/sampled paths, plus the total observation cost at real event rates. Validate metric names, units, sample weighting, missing-event behavior, dynamic configuration, and failure diagnostics affected by the change. Confirm that the observer no longer dominates without making the information unusable.

Stop once the remaining overhead is proportionate to required visibility. If exact or rare-event information is necessary, preserve it and optimize its implementation rather than assuming it can be sampled away.

Sources: [Reduce stats collection costs](https://abseil.io/fast/hints.html#reduce-stats-collection-costs); [Avoid logging on hot code paths](https://abseil.io/fast/hints.html#avoid-logging-on-hot-code-paths); [Specialized logging and compiler effects](https://abseil.io/fast/hints.html#avoid-unnecessary-work); [Combined logging and alarm examples](https://abseil.io/fast/hints.html#cls-that-demonstrate-multiple-techniques).
