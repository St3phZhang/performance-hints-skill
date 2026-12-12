# Protocol Buffer costs

Read when message construction, traversal, parsing, serialization, retention, or generated code contributes meaningful cost. The source's roughly 20x point-list example includes construction and summation; its “often 5x wire size” memory observation is historical, workload-dependent evidence, not a forecast.

## Representation and schema

1. **Require a serialization need.** For data never serialized, consider ordinary structs/arrays. For hot internal processing, compare a compact representation plus boundary conversion against keeping messages throughout; include conversion cost.
2. **Avoid unnecessary message hierarchy.** Extra wrappers add message objects, traversal, tags, lengths, and often allocations. Flatten new schemas where semantics permit. Existing presence and wire contracts require a migration, not an in-place type change.
3. **Allocate small tags deliberately.** Field numbers 1–15 use one-byte tags; 16–2047 use two. Give frequent fields small numbers and leave room for growth. Never renumber deployed fields to save bytes. [Encoding](https://protobuf.dev/programming-guides/encoding/).
4. **Choose integer encoding from values.** Small nonnegative values favor varints; frequently negative small values favor `sint32`/`sint64`; broadly distributed large values or hashes can favor `fixed32`/`fixed64`. Include signedness, overflow, wire compatibility, and decode CPU in the decision.
5. **Pack repeated numeric primitives.** Proto2 needs `[packed=true]`; proto3 packs packable repeated primitives by default. Fixed-width payload length reveals element count; varint byte length does not. Packing removes per-element tags, but allocation behavior remains runtime-specific. [Wire format](https://protobuf.dev/programming-guides/encoding/).
6. **Use `bytes` for binary data.** `string` carries UTF-8 semantics and may require validation. Size alone does not justify changing text to bytes; preserve consumer and JSON contracts. [Language guide](https://protobuf.dev/programming-guides/proto3/).

## Copies and ownership

7. **Investigate `string_type=VIEW`.** It generates C++ `string_view` accessors; that alone does not guarantee zero-copy parsing. The source names `ParseFromStringWithAliasing`: verify availability and its actual contract before use. Aliased serialized storage must remain valid and unchanged for every reader. [String-view APIs](https://protobuf.dev/reference/cpp/string-view/).
8. **Consider Cord for large payloads.** Sharing/chunking can reduce copies and appends; tree/refcount overhead can lose for small fields or contiguous access. Public C++ documentation specifies singular `bytes` support, excluding `string` and repeated fields. Verify the release's annotation syntax and parsing path. [Generated-code guide](https://protobuf.dev/reference/cpp/cpp-generated/#singular-bytes-fields-with-cord-support).
9. **Use C++ arenas for compatible lifetimes.** A stack-allocated top-level message can still allocate submessages and strings on the heap. Amortize submessage/repeated-field allocation and bulk reclamation. Short-lived objects in long-lived arenas retain memory. Cross-arena operations can copy; string storage and cleanup are implementation-specific. Do not assume all allocations disappear or destruction is literally free. [Arena guide](https://protobuf.dev/reference/cpp/arenas/).

## Retained state and dependency costs

10. **Keep `.proto` dependencies small.** Large files can pull unnecessary generated code and descriptors into builds. Measure actual linking. Extensions or `Any` can loosen dependencies where supported, with their own API and runtime costs. [File organization](https://protobuf.dev/best-practices/1-1-1/).
11. **Consider serialized in-memory storage.** Long-lived, rarely accessed messages may use less memory serialized. Repeated decoding, latency, temporary allocations, and cache duplication can reverse the benefit.
12. **Compare native maps with protobuf maps.** The source favors repeated entry messages plus a native lookup map. Include index construction, duplicates, ordering, ownership, and interoperability; do not impose a blanket map ban.
13. **Parse a compatible subset message.** Match required field numbers, types, and semantics; other fields become unknown. Unknown data still needs scanning and may be retained. Discard only when forwarding/round-trip requirements allow it; discarding after parsing does not undo parsing costs.
14. **Reuse messages and scratch buffers.** Hoist reusable objects outside loops and reset their logical state; distinguish replacement parsing from merging. Retained capacity follows peak inputs, so bound retention or periodically reconstruct at a safe boundary.

Measure representative field/value distributions, parse/serialize CPU, allocations, live/peak memory, wire bytes, and code size. Verify schema compatibility and unknown-field behavior. Source: “Protocol Buffer advice” and “Reuse temporary objects”; snapshot and extension provenance: [sources.md](sources.md).
