#!/usr/bin/env python3
"""Validate Agent Skill directories against structural and token-hygiene rules."""

from __future__ import annotations

import glob
import os
import re
import sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, ".github", "skills")
MAX_BODY_LINES = 120
MAX_DESC_CHARS = 500
PRIVATE_PATH_RE = re.compile(r"/home/[a-zA-Z0-9._-]+/")


def validate_skill(skill_dir: str) -> list[str]:
    """Return a list of validation errors for a single skill folder."""
    errors: list[str] = []
    folder_name = os.path.basename(skill_dir)
    md_path = os.path.join(skill_dir, "SKILL.md")

    if not os.path.isfile(md_path):
        return [f"{folder_name}: missing SKILL.md"]

    with open(md_path, "r", encoding="utf-8") as fh:
        raw = fh.read()

    if not raw.startswith("---\n"):
        return [f"{folder_name}: missing YAML frontmatter opening '---'"]

    parts = raw.split("---\n", 2)
    if len(parts) < 3:
        return [f"{folder_name}: unclosed YAML frontmatter"]

    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        return [f"{folder_name}: invalid YAML frontmatter ({exc})"]

    name = meta.get("name", "")
    desc = meta.get("description", "")

    if name != folder_name:
        errors.append(f"{folder_name}: frontmatter name '{name}' != directory '{folder_name}'")
    if not isinstance(desc, str) or len(desc.strip()) < 20:
        errors.append(f"{folder_name}: description must be >= 20 chars")
    elif len(desc) > MAX_DESC_CHARS:
        errors.append(f"{folder_name}: description exceeds {MAX_DESC_CHARS} chars ({len(desc)})")

    body_lines = parts[2].splitlines()
    if len(body_lines) > MAX_BODY_LINES:
        errors.append(f"{folder_name}: body too long ({len(body_lines)} > {MAX_BODY_LINES} lines)")

    if PRIVATE_PATH_RE.search(raw):
        errors.append(f"{folder_name}: contains hardcoded /home/<user>/ path; use ~/ instead")

    return errors


def main() -> int:
    if not os.path.isdir(SKILLS_DIR):
        print(f"Skills directory not found: {SKILLS_DIR}", file=sys.stderr)
        return 1

    skill_dirs = sorted(p for p in glob.glob(os.path.join(SKILLS_DIR, "*")) if os.path.isdir(p))
    if not skill_dirs:
        print("No skills found.", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    for sdir in skill_dirs:
        errs = validate_skill(sdir)
        all_errors.extend(errs)
        status = "PASS" if not errs else "FAIL"
        print(f"[{status}] {os.path.basename(sdir)}")

    if all_errors:
        print("\nValidation errors:", file=sys.stderr)
        for err in all_errors:
            print(f" - {err}", file=sys.stderr)
        return 1

    print(f"\nAll {len(skill_dirs)} skills passed validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
