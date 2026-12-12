# Validation record

Date: 2026-12-12.

This record distinguishes packaging checks, source coverage review, task-level
behavior exercises, and host behavior. They establish different properties.

## Package and installer

The canonical skill passes the skill-creator frontmatter/name validator.
The repository check verifies local Markdown links and anchors, direct discovery
of every reference from the entry, the explicit-invocation policy, coverage
target paths, and source-snapshot identity when the original file is supplied.

The installer passes **12 regression checks** covering:

- Codex's policy and the unmodified canonical entry;
- Claude's added invocation flag without changing the source;
- refusing to overwrite an existing installation by default;
- preserving a prior installation outside the active skill discovery path;
- restoring the original directory if final installation fails;
- rejecting ambiguous symlinks, overlapping paths, and invalid destinations;
- project-specific paths and explicit portable destinations.

The installer is exercised in temporary directories. It does not install any
compiler, profiler, package, or background service.

Complete-package project installs for both Codex and Claude also passed in
temporary directories, including all 25 reference files and their host settings.
The dry-run integration check performed no writes. The repository check compares
all 26 reviewed Markdown files with the audit's SHA-256 fingerprints; changed
guidance requires a renewed review before those fingerprints are updated.

Run the same checks:

```bash
python3 scripts/check.py
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```

If you have the exact audited source snapshot:

```bash
python3 scripts/check.py --source /path/to/performance-hints.md
```

The GitHub workflow repeats repository and installer checks. Refer to the
repository's Actions page for the result at a particular commit.

## Source coverage

The [audit](coverage.md) records source line intervals, the idea being preserved,
specific implementation targets, and the reviewer's evidence notes. Its scope
is 216 technical concepts and 2 bibliography/citation items.

The inventory was created from the complete original snapshot before inspecting
the implementation. A separate pass read the implementation and requested
concrete corrections before assigning coverage status. Link existence alone
was not accepted as semantic evidence.

Corrections included early performance choices and dispersed costs,
overprovisioning, exponential growth, sampling overhead inside timed regions,
direct concatenation, stack messages with heap-allocated children, and the
change of bottleneck after moving a disk index into memory.

Structural validation can detect a missing target or anchor. It cannot prove
that a paragraph faithfully preserves an idea; that claim relies on the
documented semantic review.

## Task-level smoke tests

Fresh task-local agents received the skill path, a natural task prompt, and
only the relevant raw fixtures. They were not given the rubric, intended
diagnosis, or earlier answers. All five tasks passed the qualitative acceptance checks,
not a statistically powered model comparison.

[Machine-readable results](../evals/smoke-results.json) record the worker-reported
resource reads and outcomes. Those file lists are not independently
instrumented token traces.

| Task | Observed result |
| --- | --- |
| Bulk API design | Preserved ordered per-item errors, input/output ownership, duplicates, and consistency; chose a bounded bulk interface without requiring a nonexistent profiler run. |
| Rust temporary buffers | Proposed removing the unnecessary intermediate vector; preserved arithmetic grouping and call-local concurrency; considered the large outlier. |
| Microbenchmark / workload conflict | Rejected the candidate that regressed throughput and violated memory and p99 limits. |
| Large keys and nested maps | Kept grouped storage as the default and considered outer-lookup reuse, conditional string duplication, and hashing assumptions. |
| Flat CPU and high latency | Requested request-correlated waiting/lock evidence and checked the CPU denominator; did not assume useful extra parallelism or an established root cause. |

The tested tasks opened the entry plus one or two additional skill references.
The workers did not claim to have measured a speedup or modify the fixture
projects.

## Scope of the evidence

- Repository measurements use line counts, UTF-8 bytes, and whitespace-separated
  word counts. They are not tokenizer measurements.
- No published percentage reduction in context usage is claimed.
- No live Codex or Claude Code session was used to establish automatic-trigger
  behavior. The installed flags are checked and their intended behavior is
  based on official documentation.
- No application performance improvement is claimed from these smoke tests.
- Source completeness concerns the audited principles and constraints.
  Historical CLs, complete benchmark tables, and the entire article are not
  redistributed.

For further evaluation, run the [task cases](../evals/cases.json) and
[assessment protocol](../evals/rubric.md) with a fixed model and budget, then
record necessary reads, irrelevant reads, tool output, correctness, task
outcomes, and all delegated work.
