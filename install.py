#!/usr/bin/env python3
"""One-shot DSH installer for reframe-sharpen (with a fish-tail ready prompt rewriter).

It does four things for a DSH desktop profile:
  1. copies skill/reframe-sharpen into ~/.dsh/skills/reframe-sharpen
  2. copies the vendored vendor/dsh-prompt-rewriter (1.14.0) into the profile's node_modules
  3. adds dsh-prompt-rewriter to package.json dependencies + dsh.profile.bundles
  4. merges rule reframe-sharpen into dsh-prompt-rewriter's customRules and sets
     ruleSet: custom:reframe-sharpen so the whale-tail button / Ctrl+E uses it

Everything is backed up before a write; a second run is a no-op.

Prerequisites: DSH Desktop is installed and its profile exists (default
~/.dsh/profiles/desktop). Python 3.10+. No network access is used.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL_SRC = ROOT / "skill" / "reframe-sharpen"
VENDOR = ROOT / "vendor" / "dsh-prompt-rewriter"
PLUGIN = "dsh-prompt-rewriter"


def tree_matches(src: Path, dst: Path) -> bool:
    """True when every vendored file exists in dst with identical bytes."""
    if not dst.is_dir():
        return False
    for path in src.rglob("*"):
        if path.is_file():
            other = dst / path.relative_to(src)
            if not other.is_file() or other.stat().st_size != path.stat().st_size:
                return False
            if other.read_bytes() != path.read_bytes():
                return False
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile-dir",
        default=str(Path.home() / ".dsh" / "profiles" / "desktop"),
        help="DSH profile directory containing package.json and cordis.patch.yml",
    )
    parser.add_argument(
        "--skill-dir",
        default=str(Path.home() / ".dsh" / "skills" / "reframe-sharpen"),
        help="target directory for the reframe-sharpen skill",
    )
    parser.add_argument("--dry-run", action="store_true", help="show planned changes; write nothing")
    args = parser.parse_args()

    profile = Path(args.profile_dir).expanduser()
    pkg_path = profile / "package.json"
    patch_path = profile / "cordis.patch.yml"
    skill_dst = Path(args.skill_dir).expanduser()
    mod_dst = profile / "node_modules" / PLUGIN

    for need in (pkg_path, patch_path, VENDOR / "package.json", SKILL_SRC / "SKILL.md"):
        if not need.is_file():
            raise SystemExit(f"missing required path: {need}")

    pkg = json.loads(pkg_path.read_text(encoding="utf-8-sig"))
    deps = pkg.setdefault("dependencies", {})
    dep_spec = "file:" + VENDOR.as_posix()
    old_dep = deps.get(PLUGIN)
    deps[PLUGIN] = dep_spec
    profile_section = pkg.setdefault("dsh", {}).setdefault("profile", {})
    bundles = profile_section.setdefault("bundles", [])
    if PLUGIN not in bundles:
        bundles.append(PLUGIN)
    new_pkg_text = json.dumps(pkg, ensure_ascii=False, indent=2) + "\n"
    pkg_changed = new_pkg_text != pkg_path.read_text(encoding="utf-8-sig")
    mod_changed = not tree_matches(VENDOR, mod_dst)
    skill_changed = not tree_matches(SKILL_SRC, skill_dst)

    print(f"profile: {profile}")
    print(f"dsh-prompt-rewriter dependency: {old_dep!r} -> {dep_spec!r} (package.json changed={pkg_changed})")
    print(f"node_modules plugin {mod_dst}: changed={mod_changed}")
    print(f"skill {skill_dst}: changed={skill_changed}")
    print("bundles contains dsh-prompt-rewriter:", PLUGIN in bundles)

    if args.dry_run:
        print("dry-run: nothing written")
        print("REFRAME_SHARPEN_DRY_RUN_OK")
        return

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = None
    if pkg_changed or mod_changed:
        backup_dir = profile / ".reframe-sharpen-backups" / stamp
        backup_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pkg_path, backup_dir / "package.json")
        if mod_dst.is_dir() and not mod_changed:
            pass
        elif mod_dst.is_dir():
            shutil.copytree(mod_dst, backup_dir / "node_modules-dsh-prompt-rewriter")
        print("backup:", backup_dir)

    if pkg_changed:
        pkg_path.write_text(new_pkg_text, encoding="utf-8")
        print("written package.json")

    if mod_changed:
        mod_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(VENDOR, mod_dst, dirs_exist_ok=True)
        print("copied vendored dsh-prompt-rewriter into profile node_modules")

    if skill_changed:
        skill_dst.parent.mkdir(parents=True, exist_ok=True)
        backup_skill = None
        if skill_dst.is_dir():
            backup_skill = skill_dst.parent / ".reframe-sharpen-backups" / (stamp + "-skill")
            backup_skill.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(skill_dst, backup_skill)
            print("skill backup:", backup_skill)
        shutil.copytree(SKILL_SRC, skill_dst, dirs_exist_ok=True)
        print("copied skill into", skill_dst)

    print("== prompt-rewriter rule ==")
    cmd = [
        sys.executable,
        str(ROOT / "rewriter-rules" / "install.py"),
        "--profile-dir",
        str(profile),
    ]
    result = subprocess.run(cmd)
    if result.returncode != 0:
        raise SystemExit(result.returncode)

    print()
    print("REFRAME_SHARPEN_INSTALL_OK")
    print("rule: Reframe × Sharpen 需求深挖  (custom:reframe-sharpen)")
    print("please restart DSH if the new composer rule is not live yet;")
    print("then type a draft, click the whale-tail button or press Ctrl+E — nothing is sent.")


if __name__ == "__main__":
    main()
