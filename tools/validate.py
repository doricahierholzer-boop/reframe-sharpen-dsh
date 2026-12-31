#!/usr/bin/env python3
"""Small read-only sanity checks for this repo. No dependencies."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skill" / "reframe-sharpen"
RULES_DIR = ROOT / "rewriter-rules"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("FAIL: " + message)


def main() -> None:
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    check(m is not None, "SKILL.md frontmatter missing")
    front = m.group(1)
    check("\nname: reframe-sharpen" in "\n" + front, "skill name must be reframe-sharpen")
    check("\ndescription:" in "\n" + front, "skill description missing")

    for name in [
        "acceptance-checklist.md", "minimal-experiment.md",
        "blast-radius-checklist.md", "decision-log.tsv",
        "example-orca.md", "pilot-scorecard.md",
    ]:
        check((SKILL_DIR / "references" / name).is_file(), f"missing reference: {name}")
        check(name in text, f"SKILL.md does not reference {name}")

    sys.path.insert(0, str(RULES_DIR))
    import build  # noqa: E402

    entries = build.build_rules()
    json_text = (RULES_DIR / "custom-rules.json").read_text(encoding="utf-8")
    check(json.loads(json_text) == entries, "custom-rules.json is out of date with build.py")
    check(len(json_text) <= build.TEXT_LIMIT, "customRules text too long")
    check(len(entries) <= build.MAX_RULES, "too many rules")
    for entry in entries:
        check(bool(re.fullmatch(r"[A-Za-z0-9_-]{1,32}", entry["id"])), "bad rule id")
        check(1 <= len(entry["name"]) <= build.NAME_LIMIT, "bad rule name")
        check(1 <= len(entry["body"]) <= build.BODY_LIMIT, "bad rule body length")
    check(len(entries) == 1 and entries[0]["id"] == "reframe-sharpen", "expected the one merged reframe-sharpen rule")

    for required in ["LICENSE", "THIRD_PARTY_NOTICES.md", "CHANGELOG.md", "README.md"]:
        check((ROOT / required).is_file(), f"missing {required}")

    vendor = ROOT / "vendor" / "dsh-prompt-rewriter"
    vendor_pkg = json.loads((vendor / "package.json").read_text(encoding="utf-8"))
    check(vendor_pkg.get("name") == "dsh-prompt-rewriter", "vendor package name mismatch")
    check(vendor_pkg.get("version") == "1.14.0", "vendor version mismatch")
    for name in ["index.js", "client.js", "cordis.patch.yml", "LICENSE", "NOTICE.md", "AUTHORS"]:
        check((vendor / name).is_file(), f"missing vendor file: {name}")
    for dep in ["@deepseek-ai/schemastery", "@deepseek-ai/cosmokit", "@standard-schema/spec"]:
        check((vendor / "node_modules" / dep / "package.json").is_file(), f"missing vendor dependency: {dep}")

    print(
        f"OK: {len(entries)} rule, skill + {len(list((SKILL_DIR / 'references').iterdir()))} references, "
        "vendor dsh-prompt-rewriter " + vendor_pkg["version"]
    )


if __name__ == "__main__":
    main()
