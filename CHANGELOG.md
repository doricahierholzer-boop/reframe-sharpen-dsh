# Changelog

## v0.3.0 — 2026-12-31

### Changed

- **Merged the two input rules into one**: `rewriter-rules/reframe-sharpen.md` routes between Reframe and Sharpen in a single model call. `custom-rules.json` now contains one rule, `Reframe × Sharpen 需求深挖`.
- `rewriter-rules/install.py` now sets `ruleSet: custom:reframe-sharpen`, so the whale-tail button / `Ctrl+E` uses the combined rule directly; no Ctrl+J switch needed.
- New root `install.py` does the whole install in one command: copy skill, write rule, select it.
- Old separate rules moved to `rewriter-rules/legacy/` for reference only (no longer installed).
- README quick start is now fish-tail first.

## v0.2.0 — 2026-12-31

### Added

- Acceptance evidence checklist: falsifiable claim, baseline/treatment, real artifact, number check, `VERIFIED` / `NOT VERIFIED` / `INCONCLUSIVE` verdict.
- Minimal experiment card.
- Blast-radius checklist for shared interfaces / data / config changes.
- Decision log TSV template.
- `rewriter-rules/install.py` (backs up the profile patch; validates round-trip).
- `rewriter-rules/build.py` to rebuild `custom-rules.json` from the rule bodies.

### Changed

- `reframe-sharpen` SKILL: adds evidence gate, impact check, decision log and “turn lessons into checks” guidance.
- `Sharpen 需求深化` custom rule: adds evidence verdicts, impact check, decision log and rule-upgrade guidance.

## v0.1.0 — 2026-12-28

- Initial local adaptation: `reframe-sharpen` skill, two `dsh-prompt-rewriter` custom rules, pilot scorecard, example.
