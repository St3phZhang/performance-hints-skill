#!/usr/bin/env python3
"""Check packaging and audit integrity. This does not prove semantic coverage."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "performance-hints"


def headings(text: str) -> set[str]:
    seen: Counter[str] = Counter()
    result = set()
    for line in text.splitlines():
        if not re.match(r"^#{1,6}\s", line):
            continue
        title = re.sub(r"^#{1,6}\s+", "", line).strip()
        title = title.replace("`", "")
        slug = re.sub(r"[^\w\s-]", "", title.lower()).replace(" ", "-")
        number = seen[slug]
        seen[slug] += 1
        result.add(slug if number == 0 else f"{slug}-{number}")
    result.update(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)["\']', text))
    return result


def check(root: Path, source: Path | None = None) -> tuple[list[str], dict]:
    skill = root / "skills" / "performance-hints"
    errors = []
    entry_path = skill / "SKILL.md"
    if not entry_path.is_file():
        return ["Missing SKILL.md"], {}
    entry = entry_path.read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)\n---\n", entry, re.S)
    if not match:
        errors.append("Invalid entry frontmatter.")
    else:
        front = match.group(1)
        if not re.search(r"^name: performance-hints$", front, re.M):
            errors.append("Wrong skill name.")
        if not re.search(r"^description: .+", front, re.M):
            errors.append("Missing description.")
        if "disable-model-invocation" in front:
            errors.append("Claude override belongs in the installed Claude copy.")
    config = skill / "agents" / "openai.yaml"
    if not config.is_file() or "allow_implicit_invocation: false" not in config.read_text():
        errors.append("Missing explicit-only Codex policy.")
    references = sorted((skill / "references").glob("*.md"))
    for path in references:
        relative = path.relative_to(skill).as_posix()
        if f"({relative})" not in entry:
            errors.append(f"Reference is not directly discoverable from entry: {relative}")
    for path in sorted(root.rglob("*.md")):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        if re.search(r"\b(?:TODO|FIXME)\b", text):
            errors.append(f"Unresolved placeholder: {path.relative_to(root)}")
        for target in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", text):
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("//"):
                continue
            local, _, fragment = target.partition("#")
            resolved = (path.parent / local).resolve() if local else path.resolve()
            if not resolved.is_relative_to(root.resolve()):
                errors.append(f"Link escapes repository: {path.relative_to(root)} -> {target}")
                continue
            if not resolved.exists():
                errors.append(f"Broken link: {path.relative_to(root)} -> {target}")
            elif fragment and resolved.is_file() and resolved.suffix == ".md":
                if fragment not in headings(resolved.read_text(encoding="utf-8")):
                    errors.append(f"Missing anchor: {path.relative_to(root)} -> {target}")
    audit_path = root / "docs" / "coverage.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
    items = audit.get("items", [])
    if not items:
        errors.append("Missing coverage inventory.")
    seen_ids = set()
    source_line_count = audit.get("source", {}).get("lines", 0)
    for item in items:
        ident = item.get("id")
        if not ident or ident in seen_ids:
            errors.append(f"Missing or duplicate coverage ID: {ident}")
        seen_ids.add(ident)
        if item.get("status") not in ("covered", "out-of-scope", "ancillary"):
            errors.append(f"Unresolved coverage status: {ident}: {item.get('status')}")
        bounds = item.get("source_lines", [])
        if len(bounds) != 2 or not all(isinstance(n, int) for n in bounds) or not 1 <= bounds[0] <= bounds[1] <= source_line_count:
            errors.append(f"Invalid source line interval: {ident}")
        if item.get("status") == "covered" and not item.get("targets"):
            errors.append(f"Covered item has no evidence target: {ident}")
        for target in item.get("targets", []):
            local, _, fragment = target.partition("#")
            path = skill / local
            if not path.is_file():
                errors.append(f"Missing coverage target: {ident}: {target}")
            elif fragment and fragment not in headings(path.read_text(encoding="utf-8")):
                errors.append(f"Missing coverage target anchor: {ident}: {target}")
    if source:
        actual = hashlib.sha256(source.read_bytes()).hexdigest()
        if actual != audit.get("source", {}).get("sha256"):
            errors.append("Source snapshot SHA-256 does not match the audit.")
    for record in audit.get("summary", {}).get("reviewed_files", []):
        path = skill / record["path"]
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != record.get("sha256"):
            errors.append(f"Reviewed content changed; renew its audit: {record['path']}")
    summary = {
        "entry_lines": len(entry.splitlines()),
        "entry_words": len(entry.split()),
        "entry_bytes": len(entry.encode()),
        "reference_files": len(references),
        "reference_words": sum(len(p.read_text().split()) for p in references),
        "coverage_items": len(items),
        "coverage_status": dict(Counter(i.get("status") for i in items)),
        "checks": "structural; semantic coverage requires the documented human/agent audit",
    }
    return errors, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Optional original Markdown snapshot for hash verification.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    errors, summary = check(ROOT, args.source)
    if args.json:
        print(json.dumps({"ok": not errors, "errors": errors, **summary}, indent=2))
    else:
        print(json.dumps(summary, indent=2))
        for error in errors:
            print("ERROR:", error)
        print("PASS" if not errors else "FAIL")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
