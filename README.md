# Performance Hints

**Performance engineering for coding agents, one decision at a time.**

Turn [Jeff Dean and Sanjay Ghemawat's *Performance Hints*](https://abseil.io/fast/hints.html) into an on-demand skill for **Codex** and **Claude Code**. Start with the workload, find the relevant mechanism, make a testable change, and check the result.

**Explicit invocation · Progressive disclosure · C++ / Rust / Go · Auditable source coverage**

[Get started](#get-started) · [How it works](#how-it-works) · [What's covered](#whats-covered) · [Coverage audit](docs/coverage.md) · [Validation](docs/validation.md)

## What you get

A performance investigation should leave room for your code, profiles, and experiments. This skill starts with a short decision guide and reads focused references only when they can change the next action.

- **Evidence before a performance claim.** Reuse a valid baseline. Separate cost estimates, historical examples, and measurements from the current task.
- **Two useful modes.** Review a design before code exists, or carry a measured optimization through correctness and workload validation.
- **Conditions travel with the advice.** Arena lifetime, retained buffer capacity, iterator stability, batching latency, and false sharing are part of the rule you read.
- **Language details arrive when needed.** Shared mechanisms plus concise C++, Rust, Go, and Protobuf guidance.
- **A reason to stop reading.** Once a candidate, its constraints, and a verification method are clear, work on the code. Let new evidence determine the next reference.
- **Traceable decisions.** The [coverage matrix](docs/coverage.md) links source concepts to concrete implementation sections.

The runtime skill is instruction-only. It uses your project's tools and has no background process, MCP server, or automatic profiler installation.

## Get started

Requires Git and Python 3.10+ for the installer. The installed skill itself has no Python dependency.

```bash
git clone https://github.com/St3phZhang/performance-hints-skill.git
cd performance-hints-skill
```

### Codex

```bash
python3 scripts/install.py --target codex
```

Installs into `~/.agents/skills/performance-hints` with
`policy.allow_implicit_invocation: false`.

Use it explicitly:

```text
$performance-hints Optimize this decoder for end-to-end scan throughput.
Preserve its output and error behavior. Use the existing benchmark.
```

### Claude Code

```bash
python3 scripts/install.py --target claude
```

Installs into `~/.claude/skills/performance-hints` and adds
`disable-model-invocation: true` to that copy.

```text
/performance-hints Review this data structure for allocation and cache costs.
We are choosing the design; explain the conditions behind your recommendation.
```

Both installers default to explicit invocation. The portable source keeps platform extensions separate; copying the canonical folder directly into Claude Code requires adding its invocation setting yourself.

### Project installation and updates

Run the installer from your target project with `--scope project`, using the path to this clone:

```bash
python3 /path/to/performance-hints-skill/scripts/install.py --target codex --scope project
```

Use `--target claude` for the project's `.claude/skills` directory. Preview the destination with `--dry-run`.

An existing installation is preserved by default. After pulling an update, use `--replace` to install the new version and move the old directory into `~/.local/state/performance-hints/backups`, outside normal skill discovery. Use `--backup-dir` for a different backup location on the same filesystem.

For another Agent Skills host:

```bash
python3 scripts/install.py --target portable --destination /your/skills/performance-hints
```

Configure invocation in that host. The portable format alone cannot guarantee manual-only activation.

## How it works

```mermaid
flowchart TD
    A["Invoke performance-hints"] --> B{"Current task"}
    B -->|Design or review| C["Estimate cost and constraints"]
    B -->|Measured optimization| D["Inspect baseline and evidence"]
    C --> E["Read the relevant mechanism"]
    D --> E
    E --> F["Act and verify"]
    F --> G{"New evidence?"}
    G -->|Needs another decision| E
    G -->|Goal met or hypothesis rejected| H["Report the result"]
```

The initial guide directly links to every reference. It does not require reading all the cards, the full article, or this README.

One possible path through a Rust allocation investigation:

| Stage | Read or do |
| --- | --- |
| Establish the task | Read `SKILL.md`; inspect the existing workload and baseline |
| Allocation evidence points to scratch buffers | Read `allocation.md` |
| A borrowing or lifetime question remains | Read the relevant Rust note and the affected code |
| The change is understood | Implement and verify it |
| End-to-end evidence identifies a new cost | Choose the next card only if needed |

A design-only API review can stop after a cost argument, a proposed interface, and a validation plan. It does not need to invent a profiling exercise.

### What “progressive disclosure” means here

The host loads the entry when the skill is invoked. The agent then selects independent reference files using observations, questions, and stop conditions.

File splitting creates the opportunity to read less. The reading discipline guides that choice. Strict token limits and unloading already-read messages are host capabilities; this skill does not claim to enforce them.

## What's covered

| Area | Examples |
| --- | --- |
| Estimation and measurement | Operation counts, resource cost versus latency, representative benchmarks, noise, flat profiles |
| API and algorithm choices | Bulk interfaces, views, precomputed context, encapsulation, hashing, repeated traversals |
| Memory and ownership | Compact layout, indices, arrays and bitsets, inline storage, arenas, reserve, reuse, copying |
| Avoiding work | Fast paths, precomputation, lazy evaluation, caching, specialization, compiler visibility |
| Code footprint | Inlining, cold paths, template instantiations, common container operations |
| Parallelism and synchronization | Work granularity, critical sections, sharding, hash entropy, false sharing, buffered channels |
| SIMD and instrumentation | Vectorized work, grouped encoding, counter/statistics costs, logging and sampling |
| Protobuf | Representation, wire encoding, arenas, copies, retained messages, subset parsing and compatibility |
| Language differences | C++ containers and contracts, Rust ownership and layout, Go allocation and retention |

See the [skill's routing table](skills/performance-hints/SKILL.md#route-by-the-current-question) for the actual entry points.

### Advice that keeps its counterexamples

- A compound-key map can remove nested lookups. Repeating a large outer key thousands of times can make nesting the better representation.
- Reusing a buffer can remove allocations. An exceptional input can leave its capacity far above the normal workload.
- Batching can amortize a lock. Longer critical sections or accumulation delays can erase the gain.
- More parallelism can reduce elapsed time. Saturated bandwidth and shared state can make scaling worse.

Those conditions live beside the mechanism, not in an appendix the agent may never open.

## Source coverage and provenance

This project audits the complete Markdown snapshot of *Performance Hints*, including its expanded examples. The inventory separates **216 technical concepts** from **2 bibliography/citation items**.

[Read the audit](docs/coverage.md) or inspect the [machine-readable inventory](docs/coverage.json).

Coverage is assessed at the level of principles, conditions, and decision-relevant examples. Historical change lists and benchmark tables are not reproduced line for line. The original article remains the authority for its claims. Rust and Go implementation notes are labeled extensions with official documentation links.

The source scope is general performance within one binary. Distributed-system tuning and ML accelerator optimization need additional domain guidance.

## Validate or contribute

```bash
python3 scripts/check.py
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```

The structural check verifies local links, directly discoverable resources, invocation policy, and audit targets. Installer checks cover platform adaptation, refusal to overwrite by default, backups, and rollback. Structural checks do not establish semantic coverage or live-host activation behavior.

[Behavioral exercises](evals/cases.json) cover API design, Rust scratch lifetime, conflicting microbenchmark results, large map keys, and waiting-heavy flat profiles. [Validation notes](docs/validation.md) record what was actually run and what remains host-dependent.

For a new rule, include its trigger, applicability conditions, a falsification or validation step, and a source. Keep implementation examples separate when the mechanism stands on its own. Add evidence before advertising a speedup or context-saving percentage.

| Location | Purpose |
| --- | --- |
| [`skills/performance-hints/`](skills/performance-hints/SKILL.md) | Installable skill and focused references |
| [`scripts/`](scripts/install.py) | Installer and structural validation |
| [`docs/coverage.md`](docs/coverage.md) | Source-to-implementation audit |
| [`evals/`](evals/rubric.md) | Reproducible task prompts, fixtures, and assessment protocol |

## Credits and license

Based on *Performance Hints* by **Jeff Dean and Sanjay Ghemawat**. This is an independent adaptation, with attribution and scope described in [NOTICE](NOTICE).

Original repository instructions, examples, scripts, and documentation are available under the [MIT license](LICENSE). Linked source material retains its own rights and terms.
