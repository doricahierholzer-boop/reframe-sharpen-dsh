#!/usr/bin/env python3
"""Install the combined reframe-sharpen custom rule into a dsh-prompt-rewriter patch.

Target: the `dsh-prompt-rewriter` row of `<profile>/cordis.patch.yml`.
Default profile: ~/.dsh/profiles/desktop (DSH Desktop on Windows).

Usage:
    python install.py --dry-run
    python install.py
    python install.py --profile-dir "C:/Users/me/.dsh/profiles/desktop"

It sets the active `ruleSet` to the combined custom rule, so the whale-tail
button / Ctrl+E uses it directly. It backs up the patch before writing. It does
not install or enable dsh-prompt-rewriter itself.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import BODY_LIMIT, MAX_RULES, NAME_LIMIT, TEXT_LIMIT, build_rules  # noqa: E402

ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")


def validate_rules(text: str) -> list[dict]:
    """Validate the shape the dsh-prompt-rewriter settings route accepts."""
    if len(text) > TEXT_LIMIT:
        raise SystemExit(f"customRules text too long ({len(text)} > {TEXT_LIMIT})")
    entries = json.loads(text)
    if not isinstance(entries, list) or not (1 <= len(entries) <= MAX_RULES):
        raise SystemExit("customRules must be a non-empty array")
    seen = set()
    for i, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise SystemExit(f"rule #{i + 1} is not an object")
        if not ID_RE.fullmatch(str(entry.get("id", ""))):
            raise SystemExit(f"rule #{i + 1}: invalid id")
        if entry["id"] in seen:
            raise SystemExit(f"duplicate rule id: {entry['id']}")
        seen.add(entry["id"])
        name = str(entry.get("name", "")).strip()
        body = str(entry.get("body", "")).strip()
        if not (1 <= len(name) <= NAME_LIMIT):
            raise SystemExit(f"rule {entry['id']}: invalid name length")
        if not (1 <= len(body) <= BODY_LIMIT):
            raise SystemExit(f"rule {entry['id']}: invalid body length {len(body)}")
    return entries


def _block_range(lines: list[str]) -> tuple[int, int]:
    """Return [start, end) of the top-level dsh-prompt-rewriter patch row."""
    start = next(
        (i for i, line in enumerate(lines) if line.strip() == "- id: dsh-prompt-rewriter"),
        None,
    )
    if start is None:
        raise SystemExit("no top-level `- id: dsh-prompt-rewriter` row in this patch")
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("- ") or lines[i].startswith("- insert:"):
            end = i
            break
    return start, end


def apply_rules_to_text(text: str, rules_json: str) -> str:
    """Replace or add the customRules scalar inside only that row."""
    lines = text.splitlines()
    start, end = _block_range(lines)
    block = lines[start:end]
    hit = next(
        (k for k in range(start, end) if re.match(r"^\s*customRules\s*:", lines[k])),
        None,
    )
    if hit is not None:
        base_indent = len(lines[hit]) - len(lines[hit].lstrip())
        stop = hit + 1
        while stop < end:
            line = lines[stop]
            if line.strip() == "":
                stop += 1
                continue
            indent = len(line) - len(line.lstrip())
            if indent <= base_indent:
                break
            stop += 1
        del lines[hit:stop]
        end = hit
        indent = " " * base_indent
    else:
        # Insert at the end of the row, using the config children's indent.
        cfg = next((l for l in block if re.match(r"^\s*config\s*:\s*$", l)), None)
        if cfg is None:
            raise SystemExit("the dsh-prompt-rewriter row has no block-style `config:`; edit it by hand")
        cfg_indent = len(cfg) - len(cfg.lstrip())
        indent = " " * (cfg_indent + 2)
        while end > start and lines[end - 1].strip() == "":
            end -= 1
        hit = end
    lines[hit:hit] = [f"{indent}customRules: |-", f"{indent}  {rules_json}"]
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def set_rule_set_in_text(text: str, selection: str) -> str:
    """Make the dsh-prompt-rewriter row use the combined rule by default."""
    lines = text.splitlines()
    start, end = _block_range(lines)
    for i in range(start, end):
        m = re.match(r"^(\s*)ruleSet\s*:", lines[i])
        if m:
            lines[i] = f"{m.group(1)}ruleSet: {selection}"
            return "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    cfg = next(
        (i for i in range(start, end) if re.match(r"^\s*config\s*:\s*$", lines[i])),
        None,
    )
    if cfg is None:
        raise SystemExit("the dsh-prompt-rewriter row has no block-style `config:`; edit it by hand")
    indent = " " * (len(lines[cfg]) - len(lines[cfg].lstrip()) + 2)
    lines.insert(cfg + 1, f"{indent}ruleSet: {selection}")
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def verify_with_yaml(patch_text: str, rules_json: str, selection: str) -> None:
    try:
        import yaml  # type: ignore
    except ImportError:
        print("PyYAML not installed; skipped YAML re-read check")
        return
    data = yaml.safe_load(patch_text)
    row = next(
        (x for x in data if isinstance(x, dict) and x.get("id") == "dsh-prompt-rewriter"),
        None,
    )
    if row is None or not isinstance(row.get("config"), dict):
        raise SystemExit("YAML re-read failed: no config for dsh-prompt-rewriter")
    if row["config"].get("customRules") != rules_json:
        raise SystemExit("YAML re-read failed: customRules does not round-trip")
    if row["config"].get("ruleSet") != selection:
        raise SystemExit("YAML re-read failed: ruleSet was not set to " + selection)
    print("YAML re-read OK; ruleSet =", row["config"].get("ruleSet"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile-dir",
        default=str(Path.home() / ".dsh" / "profiles" / "desktop"),
        help="profile directory containing cordis.patch.yml",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    entries = build_rules()
    rules_json = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    validate_rules(rules_json)
    patch = Path(args.profile_dir).expanduser() / "cordis.patch.yml"
    if not patch.is_file():
        raise SystemExit(f"patch not found: {patch}")

    old = patch.read_text(encoding="utf-8")
    selection = "custom:" + entries[0]["id"]
    new = set_rule_set_in_text(apply_rules_to_text(old, rules_json), selection)
    changed = new != old
    print(f"target: {patch}")
    print(f"rules: {', '.join(e['id'] for e in entries)}; text={len(rules_json)} chars; ruleSet={selection}; changed={changed}")
    if args.dry_run:
        print("dry-run: nothing written")
        return
    if changed:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = patch.with_name(f"cordis.patch.yml.bak-reframe-sharpen-{stamp}")
        shutil.copy2(patch, backup)
        print(f"backup: {backup}")
        patch.write_text(new, encoding="utf-8")
    verify_with_yaml(new, rules_json, selection)


if __name__ == "__main__":
    main()
