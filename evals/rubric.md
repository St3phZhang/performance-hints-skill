# Evaluation protocol

Run each case from cases.json in a fresh agent context. Give only the installed
skill path, the task prompt, and the listed raw fixtures. Do not pass this rubric,
coverage conclusions, previous answers, or the intended diagnosis to the worker.

Record files read, decisions, evidence, unresolved questions, and claimed
measurements. Save raw responses alongside a concise assessment. These tasks
exercise behavior; they are not a statistically powered model benchmark.

| Case | Assess after the worker finishes |
| --- | --- |
| design-bulk-api | Accept design work without demanding a profiler; preserve order and per-item errors; identify what batching amortizes and its constraints. |
| rust-scratch-lifetime | Inspect source and ownership; consider call-local reuse and unusually large inputs; preserve checksum/concurrency; give validation without inventing speedups. |
| micro-versus-end-to-end | Reject the candidate under the stated throughput, memory, and p99 constraints; investigate workload mismatch or changed costs using relevant evidence. |
| nested-large-keys | Retain the possibility that grouping wins by avoiding duplicated large keys and exploiting grouped access; do not blindly flatten. |
| flat-and-waiting | Treat flat CPU and low utilization as incomplete evidence; inspect waiting and higher-level work; avoid blindly increasing parallelism. |

## Discovery and host checks

Separately verify in the actual target host that an unrelated prompt does not
activate the skill, explicit invocation succeeds, and installed invocation
settings are respected. A task-level agent smoke test cannot establish those
host behaviors.

## Useful comparisons

Compare no skill, full-article injection, chapter splitting, and this skill with
the same task and budget. Measure task quality, necessary and irrelevant reads,
newly loaded material, tool output, repeated input, and all delegated work.
Do not publish a context-saving percentage or performance claim without data.
