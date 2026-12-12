# Reduce the amount of work

Read when input growth causes superlinear cost, repeated scans/sorts dominate, or a data structure supports more operations than callers require. Give operation-count changes priority over tuning individual instructions when they can materially affect the objective.

## Establish the real problem

Identify input size, density, key domain, update/query mix, ordering requirements, and whether the whole input is available. Separate one-time construction from incremental updates. Include temporary and persistent memory in the comparison. A better asymptotic bound can still lose on small inputs or unfavorable constants.

Check for avoidable quadratic or exponential growth early, especially in new code. Turning repeated all-pairs work into linear or linearithmic work can outweigh local tuning; stable systems may have fewer remaining opportunities of this kind.

## Choose a mechanism

- **Construct from the whole input.** Build a heap in linear time with bottom-up heap construction instead of repeated logarithmic insertion. For whole-graph initialization, assign ranks using reverse DFS post-order and add edges with cycle checks instead of invoking expensive incremental reordering per edge. Retain incremental operations where mutations actually require them.
- **Exploit sparsity.** Use an appropriate dynamic topological-order algorithm for a sparse lock-order graph instead of a quadratic reachability representation. Storage proportional to vertices plus edges can remove artificial size limits; retain the intended cycle/deadlock detection semantics. Dense, bounded reachability problems may instead favor a bit matrix.
- **Remove sorting that exists only for membership.** To determine whether unsorted collections share an element, build a hash set for one and probe with the other; this can replace sorting plus intersection with expected linear work. Already-sorted data can use a linear merge. Consider set size, reuse, hashing cost, collisions, and the ability to stop at the first match.
- **Require only the needed lookup.** An allocator that finds neighboring blocks from start addresses and stored lengths may use exact hash lookups instead of an interval tree. Preserve adjacency metadata during splitting and coalescing. If only priority operations are needed, consider a vector-backed adjustable heap instead of a fully ordered node set; required removal/update operations still need support.
- **Fix poor hashing.** Hash equality-relevant information with enough distribution for the actual keys. A hasher that ignores distinguishing fields can turn expected constant-time lookup into long scans. Preserve “equal implies equal hash,” including unordered/duplicate-insensitive fields; skipping an expensive field trades hashing cost against collisions.
- **Use a bounded domain.** Replace map search by direct indexing for small integer or enum keys, or use arithmetic/bit operations to select size-class bins. Include unused-domain storage and range validation. A proven small maximum can justify a fixed array plus length instead of a more general container.
- **Order work to eliminate later work.** Choose tests or search tiers using cost, selectivity, and containment. Searching a larger superset first can skip a smaller subset completely when the first result proves no match. Do not assume the smallest dataset should always be searched first.
- **Represent repeated work once.** Group values under a shared key and store repetition counts when this reduces repeated key storage, hash entries, and buffer flushes. Reproduce the required multiplicity and ordering when returning results.

## Falsify and stop

Compare construction, updates, queries, and memory at representative scales. Include empty, singleton, duplicate, skewed, collision-heavy, and boundary cases where relevant. Check that an expected-complexity claim is not presented as a worst-case guarantee.

Stop when the new operation count, semantic obligations, and decisive size range are clear. If unavailable measurements could reverse a constant-factor tradeoff, report that uncertainty. Do not rewrite a stable algorithm solely because another has a better asymptotic label.

Sources: [Algorithmic improvements](https://abseil.io/fast/hints.html#algorithmic-improvements); [Bulk heap construction](https://abseil.io/fast/hints.html#bulk-apis); [Combined changes](https://abseil.io/fast/hints.html#cls-that-demonstrate-multiple-techniques).
