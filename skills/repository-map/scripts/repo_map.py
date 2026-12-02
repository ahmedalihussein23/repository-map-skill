#!/usr/bin/env python3
"""Produce a bounded inventory of repository paths without reading file contents."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

SKIP_DIRS = {".git", ".hg", ".svn", ".venv", "venv", "node_modules", "__pycache__", "private"}
ENTRYPOINTS = {"README.md", "pyproject.toml", "package.json", "Cargo.toml", "go.mod", "Makefile", "Dockerfile", "AGENTS.md"}


def build_map(root: Path, limit: int = 5000) -> dict:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f"not a directory: {root}")
    paths: list[str] = []
    extensions: Counter[str] = Counter()
    entrypoints: list[str] = []
    truncated = False
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS or part.startswith(".") and part not in {".github"} for part in rel.parts):
            continue
        if path.is_dir() or path.is_symlink():
            continue
        if len(paths) >= limit:
            truncated = True
            break
        item = rel.as_posix()
        paths.append(item)
        ext = path.suffix.lower() or "[no extension]"
        extensions[ext] += 1
        if path.name in ENTRYPOINTS:
            entrypoints.append(item)
    return {
        "root_name": root.name,
        "file_count": len(paths),
        "truncated": truncated,
        "extensions": dict(sorted(extensions.items(), key=lambda kv: (-kv[1], kv[0]))),
        "entrypoints": entrypoints,
        "paths": paths,
        "content_read": False,
        "code_executed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    parser.add_argument("--limit", type=int, default=5000)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    try:
        result = build_map(args.root, args.limit)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(f"# Repository map: {result['root_name']}\n")
        print(f"- Files inventoried: {result['file_count']}")
        print(f"- Truncated at limit: {str(result['truncated']).lower()}")
        print("- File contents read: no")
        print("- Project code executed: no\n")
        print("## Extensions")
        for ext, count in result["extensions"].items():
            print(f"- `{ext}`: {count}")
        print("\n## Likely entry points")
        print("\n".join(f"- `{p}`" for p in result["entrypoints"]) or "- None identified by filename")
        print("\n## Paths")
        print("\n".join(f"- `{p}`" for p in result["paths"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
