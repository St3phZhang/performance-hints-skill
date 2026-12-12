# Workload notes

A Rust service scans batches of byte records and returns a checksum for each batch.
Each call to summarize owns no output borrowed from scratch storage. Calls can run
concurrently; one call's temporary state is not shared with another.

Observed record lengths in a representative 1-million-record batch:
- median: 48 bytes
- p95: 128 bytes
- p99: 192 bytes
- maximum: 8 MiB, with one such outlier

An allocation profile points at temporary buffers in summarize. There is no
usable before/after runtime comparison yet. Correctness includes the exact
wrapping checksum. Review a possible change and propose an appropriate check.
