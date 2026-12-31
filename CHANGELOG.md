# Changelog

## v0.2.0 — 2026-12-31

### Added

- Acceptance evidence checklist: falsifiable claim, baseline/treatment, real artifact, number check, `VERIFIED` / `NOT VERIFIED` / `INCONCLUSIVE` verdict.
- Minimal experiment card.
- Blast-radius checklist for shared interfaces / data / config changes.
- Decision log TSV template.
- `rewriter-rules/install.py` (backs up the profile patch; validates round-trip; does not change `ruleSet`).
- `rewriter-rules/build.py` to rebuild `custom-rules.json` from the two rule bodies.

### Changed

- `reframe-sharpen` SKILL: adds evidence gate, impact check, decision log and “turn lessons into checks” guidance; original Reframe/Sharpen flow kept.
- `Sharpen 需求深化` custom rule: adds evidence verdicts, impact check, decision log and rule-upgrade guidance; min experiment wording strengthened.

## v0.1.0 — 2026-12-28

- Initial local adaptation: `reframe-sharpen` skill, two `dsh-prompt-rewriter` custom rules, pilot scorecard, ORCA example.
