# Changelog

## v0.4.0 — 2026-12-31

### Added

- Vendored **unmodified** `dsh-prompt-rewriter` 1.14.0 plus its three MIT runtime dependencies under `vendor/dsh-prompt-rewriter/`; provenance and hashes in `vendor/UPSTREAM.md`.
- `install.py` now installs the whole fish-tail-ready stack: plugin → profile `node_modules`, package.json dependency + `dsh.profile.bundles`, skill, merged `customRules`, and `ruleSet: custom:reframe-sharpen`.
- `AGENTS.md`: machine-readable install plan for other agents, with success markers and post-install checks.
- `rewriter-rules/install.py` merges into existing `customRules` (keeps other rules), prints before/after ids and reports `REFRAME_SHARPEN_RULES_OK`.
- README is now an open, no-prerequisite install guide.

### Changed

- Repo visibility is public; anyone can read/clone.
- `tools/validate.py` also checks the vendored 1.14.0 plugin, its license files and bundled deps.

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
