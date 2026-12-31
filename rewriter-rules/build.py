#!/usr/bin/env python3
"""Build custom-rules.json from the two editable rule bodies.

No dependencies. Reads reframe.md and sharpen.md next to this file.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = [
    ("reframe", "Reframe 需求重构", "reframe.md"),
    ("sharpen", "Sharpen 需求深化", "sharpen.md"),
]
BODY_LIMIT = 4000
TEXT_LIMIT = 32000
MAX_RULES = 10
NAME_LIMIT = 40
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")


def build_rules() -> list[dict]:
    entries = []
    for order, (rule_id, name, filename) in enumerate(RULES):
        body = (HERE / filename).read_text(encoding="utf-8").strip()
        if not ID_RE.fullmatch(rule_id):
            raise SystemExit(f"invalid rule id: {rule_id!r}")
        if not (1 <= len(name) <= NAME_LIMIT):
            raise SystemExit(f"rule name too long: {name!r}")
        if not (1 <= len(body) <= BODY_LIMIT):
            raise SystemExit(f"{filename}: body length {len(body)} outside 1..{BODY_LIMIT}")
        entries.append(
            {"id": rule_id, "name": name, "body": body, "enabled": True, "order": order}
        )
    text = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    if len(text) > TEXT_LIMIT:
        raise SystemExit(f"customRules text {len(text)} > {TEXT_LIMIT}")
    if len(entries) > MAX_RULES:
        raise SystemExit("too many rules")
    return entries


def main() -> None:
    entries = build_rules()
    text = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    out = HERE / "custom-rules.json"
    out.write_text(text, encoding="utf-8")
    for e in entries:
        print(f"{e['id']}: body={len(e['body'])} name={len(e['name'])}")
    print(f"wrote {out.name} ({len(text)} chars, {len(entries)} rules)")


if __name__ == "__main__":
    main()
