#!/usr/bin/env python3
"""Install/merge the combined reframe-sharpen rule into dsh-prompt-rewriter.

Writes ONLY the dsh-prompt-rewriter row of <profile>/cordis.patch.yml:
  * merges one rule (id reframe-sharpen) into existing customRules (never drops others)
  * sets ruleSet: custom:reframe-sharpen so the whale-tail button / Ctrl+E uses it
  * backs up the patch before writing
  * idempotent; first use --dry-run to see the planned change

The default profile is ~/.dsh/profiles/desktop (DSH Desktop on Windows).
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
TARGET_ID = "dsh-prompt-rewriter"


def validate_rules(text: str) -> list[dict]:
    """Validate the shape the dsh-prompt-rewriter settings route accepts."""
    if len(text) > TEXT_LIMIT:
        raise SystemExit(f"customRules text too long ({len(text)} > {TEXT_LIMIT})")
    entries = json.loads(text)
    if not isinstance(entries, list) or len(entries) > MAX_RULES:
        raise SystemExit(f"customRules must be an array of at most {MAX_RULES} rules")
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


def _find_block(lines: list[str]) -> tuple[int, int] | None:
    """Return [start, end) of the top-level dsh-prompt-rewriter row, or None."""
    start = next(
        (i for i, line in enumerate(lines) if line.strip() == f"- id: {TARGET_ID}"),
        None,
    )
    if start is None:
        return None
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("- ") or lines[i].startswith("- insert:"):
            end = i
            break
    return start, end


def _block_range(lines: list[str]) -> tuple[int, int]:
    found = _find_block(lines)
    if found is None:
        raise SystemExit(f"no top-level `- id: {TARGET_ID}` row in this patch")
    return found


def _scalar_value(lines: list[str], line_index: int, end: int) -> str:
    """Read a simple YAML scalar (or block scalar) starting on one line."""
    raw = lines[line_index].split(":", 1)[1].strip()
    if raw in ("|", "|-", ">", ">-"):
        base = len(lines[line_index]) - len(lines[line_index].lstrip())
        block: list[str] = []
        for k in range(line_index + 1, end):
            line = lines[k]
            if line.strip() == "":
                block.append("")
                continue
            if len(line) - len(line.lstrip()) <= base:
                break
            block.append(line)
        indents = [len(l) - len(l.lstrip()) for l in block if l.strip()]
        if not indents:
            return ""
        cut = min(indents)
        return "\n".join(l[cut:] if l.strip() else "" for l in block).strip("\n")
    if raw[:1] in ("'", '"') and raw[-1:] == raw[:1]:
        if raw[0] == "'":
            return raw[1:-1].replace("''", "'")
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw[1:-1]
    return raw


def read_custom_rules(text: str) -> list[dict]:
    """Return current customRules entries; [] when absent. Never silently replaces unknown JSON."""
    lines = text.splitlines()
    found = _find_block(lines)
    if found is None:
        return []
    start, end = found
    hit = next(
        (i for i in range(start, end) if re.match(r"^\s*customRules\s*:", lines[i])),
        None,
    )
    if hit is None:
        return []
    raw = _scalar_value(lines, hit, end).strip()
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SystemExit(
            "existing customRules is not JSON I can merge safely; nothing written. "
            "Copy it out of the profile patch and merge by hand. (" + str(exc) + ")"
        ) from exc
    if not isinstance(parsed, list):
        raise SystemExit("existing customRules is not a JSON array; nothing written")
    return parsed


def read_rule_set(text: str) -> str | None:
    lines = text.splitlines()
    found = _find_block(lines)
    if found is None:
        return None
    start, end = found
    for i in range(start, end):
        m = re.match(r"^\s*ruleSet\s*:\s*(.*)$", lines[i])
        if m:
            return m.group(1).strip().strip("'\"")
    return None


def apply_rules_to_text(text: str, rules_json: str) -> str:
    """Replace or add the customRules scalar inside only that row."""
    lines = text.splitlines()
    found = _find_block(lines)
    if found is None:
        # A fresh DSH profile patch is comments plus an empty flow list `[]`.
        # Drop that placeholder so the block sequence below is valid YAML.
        meaningful = [l for l in lines if l.strip() and not l.lstrip().startswith("#")]
        if meaningful == ["[]"]:
            lines = [l for l in lines if l.strip() != "[]"]
        elif meaningful:
            raise SystemExit(
                "the profile patch is not an empty list and has no dsh-prompt-rewriter row; "
                "cannot append safely, edit it by hand"
            )
        if lines and lines[-1].strip() != "":
            lines.append("")
        lines += [
            f"- id: {TARGET_ID}",
            f"  name: {TARGET_ID}",
            "  config:",
            "    customRules: |-",
            f"      {rules_json}",
        ]
        return "\n".join(lines) + "\n"
    start, end = found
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
        (x for x in data if isinstance(x, dict) and x.get("id") == TARGET_ID),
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

    ours = build_rules()
    if len(ours) != 1:
        raise SystemExit("build.py must contain exactly one combined rule")
    entry = dict(ours[0])
    validation = validate_rules(json.dumps(ours, ensure_ascii=False))
    patch = Path(args.profile_dir).expanduser() / "cordis.patch.yml"
    if not patch.is_file():
        raise SystemExit(f"patch not found: {patch}")

    old = patch.read_text(encoding="utf-8-sig")
    old_rules = read_custom_rules(old)
    old_rule_set = read_rule_set(old)
    kept = [r for r in old_rules if not (isinstance(r, dict) and r.get("id") == entry["id"])]
    orders = [r.get("order") for r in kept if isinstance(r, dict) and isinstance(r.get("order"), int)]
    entry["order"] = (max(orders) + 1) if orders else 0
    merged = kept + [entry]
    rules_json = json.dumps(merged, ensure_ascii=False, separators=(",", ":"))
    validate_rules(rules_json)
    selection = "custom:" + entry["id"]
    new = set_rule_set_in_text(apply_rules_to_text(old, rules_json), selection)
    changed = new != old

    print(f"target: {patch}")
    print("customRules before:", [r.get("id") for r in old_rules])
    print("customRules after :", [r.get("id") for r in merged])
    print(f"ruleSet before: {old_rule_set!r} -> after: {selection!r}")
    print(f"merged rule: {entry['id']} / {entry['name']} / {len(entry['body'])} chars / {len(rules_json)} chars JSON")

    if args.dry_run:
        print("dry-run: nothing written; changed=", changed)
        return
    if changed:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = patch.with_name(f"cordis.patch.yml.bak-reframe-sharpen-{stamp}")
        shutil.copy2(patch, backup)
        print(f"backup: {backup}")
        patch.write_text(new, encoding="utf-8")
        print("written:", patch)
    else:
        print("already up to date; nothing written")
    verify_with_yaml(new, rules_json, selection)
    print("REFRAME_SHARPEN_RULES_OK")


if __name__ == "__main__":
    main()
