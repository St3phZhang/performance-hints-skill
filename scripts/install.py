#!/usr/bin/env python3
"""Install the skill with explicit invocation defaults. Python 3.10+, stdlib only."""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path
import shutil
import tempfile
import uuid

NAME = "performance-hints"
SOURCE = Path(__file__).resolve().parents[1] / "skills" / NAME


def render_entry(text: str, target: str) -> str:
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("The source SKILL.md has invalid frontmatter.")
    if target != "claude":
        return text
    head, body = text[4:].split("\n---\n", 1)
    if "disable-model-invocation:" in head:
        raise ValueError("The canonical skill unexpectedly contains a Claude override.")
    return "---\n" + head + "\ndisable-model-invocation: true\n---\n" + body


def destination_for(target: str, scope: str, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser().absolute()
    if target == "portable":
        raise ValueError("--target portable requires --destination.")
    base = Path.home() if scope == "user" else Path.cwd()
    host = ".agents" if target == "codex" else ".claude"
    return base / host / "skills" / NAME


def install(source: Path, destination: Path, target: str, replace: bool = False, backup_root: Path | None = None) -> Path | None:
    source = source.resolve()
    destination = destination.absolute()
    if not (source / "SKILL.md").is_file():
        raise ValueError(f"Missing source skill: {source}")
    if destination.name != NAME:
        raise ValueError(f"The destination directory must be named {NAME!r}.")
    if destination.is_symlink():
        raise ValueError("Refusing to replace a symlink destination.")
    if destination.exists() and not destination.is_dir():
        raise ValueError("The destination exists and is not a directory.")
    if destination.exists() and not replace:
        raise ValueError("Destination exists. Use --replace to preserve it as a backup and install.")
    resolved = destination.resolve()
    if resolved == source or resolved.is_relative_to(source) or source.is_relative_to(resolved):
        raise ValueError("Source and destination must not contain each other.")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("The source contains a symlink; refusing an ambiguous install.")
    text = render_entry((source / "SKILL.md").read_text(encoding="utf-8"), target)
    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".performance-hints-stage-", dir=destination.parent))
    backup = None
    try:
        shutil.copytree(source, stage, dirs_exist_ok=True)
        (stage / "SKILL.md").write_text(text, encoding="utf-8")
        if destination.exists():
            suffix = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
            backup_root = backup_root or Path.home() / ".local" / "state" / NAME / "backups"
            backup_root = backup_root.expanduser().absolute()
            if backup_root.resolve().is_relative_to(destination.resolve()):
                raise ValueError("Backups cannot be stored inside the installation.")
            backup_root.mkdir(parents=True, exist_ok=True)
            backup = backup_root / suffix
            destination.rename(backup)
        try:
            stage.rename(destination)
        except Exception:
            if backup is not None and not destination.exists():
                backup.rename(destination)
            raise
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return backup


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, choices=("codex", "claude", "portable"))
    parser.add_argument("--scope", choices=("user", "project"), default="user")
    parser.add_argument("--destination", help="Exact output directory, ending in performance-hints.")
    parser.add_argument("--replace", action="store_true", help="Preserve the previous directory outside skill discovery paths.")
    parser.add_argument("--backup-dir", type=Path, help="Backup root for --replace (default: ~/.local/state/performance-hints/backups).")
    parser.add_argument("--dry-run", action="store_true", help="Show the plan without writing anything.")
    args = parser.parse_args()
    try:
        destination = destination_for(args.target, args.scope, args.destination)
        if args.dry_run:
            print(f"Source: {SOURCE}\nDestination: {destination}\nTarget: {args.target}")
            print("Claude adds disable-model-invocation: true; Codex retains its explicit-only policy.")
            return 0
        backup = install(SOURCE, destination, args.target, args.replace, args.backup_dir)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Installation failed: {exc}\n")
    print(f"Installed {NAME} for {args.target}: {destination}")
    if backup:
        print(f"Previous installation preserved: {backup}")
    if args.target == "portable":
        print("Configure explicit invocation in your host; the portable format cannot enforce it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
