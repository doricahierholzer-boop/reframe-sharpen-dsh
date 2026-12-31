#!/usr/bin/env python3
"""One-shot DSH installer for reframe-sharpen.

1. Copy skill/reframe-sharpen -> ~/.dsh/skills/reframe-sharpen
2. Merge the combined rule into the desktop profile's dsh-prompt-rewriter row
3. Set ruleSet to custom:reframe-sharpen so the whale-tail button uses it

Requires dsh-prompt-rewriter to be installed in DSH first.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL_SRC = ROOT / "skill" / "reframe-sharpen"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile-dir",
        default=str(Path.home() / ".dsh" / "profiles" / "desktop"),
        help="DSH profile directory containing cordis.patch.yml",
    )
    parser.add_argument(
        "--skill-dir",
        default=str(Path.home() / ".dsh" / "skills" / "reframe-sharpen"),
        help="target directory for the reframe-sharpen skill",
    )
    parser.add_argument("--dry-run", action="store_true", help="show what would change; write nothing")
    args = parser.parse_args()

    if not (SKILL_SRC / "SKILL.md").is_file():
        raise SystemExit(f"skill source missing: {SKILL_SRC}")

    target = Path(args.skill_dir).expanduser()
    print("== skill ==")
    print(f"source: {SKILL_SRC}")
    print(f"target: {target}")
    if args.dry_run:
        print("dry-run: would copy skill files")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SKILL_SRC, target, dirs_exist_ok=True)
        print("skill copied")

    print("== prompt-rewriter rule ==")
    cmd = [
        sys.executable,
        str(ROOT / "rewriter-rules" / "install.py"),
        "--profile-dir",
        args.profile_dir,
    ]
    if args.dry_run:
        cmd.append("--dry-run")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        raise SystemExit(result.returncode)

    if not args.dry_run:
        print()
        print("Done. In DSH: type a draft, then click the whale-tail button (or press Ctrl+E).")
        print("The selected rule is custom:reframe-sharpen; nothing is sent.")


if __name__ == "__main__":
    main()
