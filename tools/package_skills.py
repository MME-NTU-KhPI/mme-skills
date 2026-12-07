#!/usr/bin/env python3
"""Check each skill of this repository and write one ZIP file for each into dist/.

Usage: python3 tools/package_skills.py

The claude.ai apps take a skill as a ZIP file with the skill folder at its top level
(the skills part of the settings). An upload fails on a header key outside the
open Agent Skills specification, on a name that differs from the folder name, and on a
description above 1,024 characters. This script checks those rules first, so a skill
that passes here also loads as a plain folder in Claude Code and as a part of the plugin.
It needs only the Python standard library.
"""
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
SKIP = {"__pycache__", ".DS_Store", "evals"}


def header(text):
    """Return the top-level keys of the YAML header, with block values joined into one line."""
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("no YAML header between two '---' lines")
    keys, key = {}, None
    for row in text[4:text.index("\n---\n", 4)].splitlines():
        m = re.match(r"([A-Za-z][\w-]*):\s*(.*)$", row)
        if m:
            key, value = m.group(1), m.group(2).strip()
            keys[key] = "" if value in (">", ">-", "|", "|-") else value.strip("\"'")
        elif key and row.strip():
            keys[key] = (keys[key] + " " + row.strip()).strip()
    return keys


def check(folder):
    keys = header((folder / "SKILL.md").read_text(encoding="utf-8"))
    name, desc, bad = keys.get("name", ""), keys.get("description", ""), []
    if set(keys) - ALLOWED:
        bad.append(f"header keys outside the specification: {sorted(set(keys) - ALLOWED)}")
    if name != folder.name:
        bad.append(f"name '{name}' differs from the folder name")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        bad.append("name: at most 64 lowercase letters, digits and hyphens")
    if "anthropic" in name or "claude" in name:
        bad.append("name holds a reserved word")
    if not desc or len(desc) > 1024 or "<" in desc:
        bad.append(f"description: {len(desc)} characters (1 to 1,024, no XML tag)")
    return desc, bad


def main():
    failed = False
    (ROOT / "dist").mkdir(exist_ok=True)
    for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
        folder = skill.parent
        desc, bad = check(folder)
        if bad:
            failed = True
            print(f"{folder.name}: NOT packaged\n  - " + "\n  - ".join(bad))
            continue
        files = [f for f in sorted(folder.rglob("*")) if f.is_file() and not SKIP & set(f.parts)]
        target = ROOT / "dist" / f"{folder.name}.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for f in files:
                z.write(f, f.relative_to(folder.parent))
        size = sum(f.stat().st_size for f in files) / 1e6
        print(f"{folder.name}: ok, {len(files)} files, {size:.2f} MB, description {len(desc)} characters -> "
              f"{target.relative_to(ROOT)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
