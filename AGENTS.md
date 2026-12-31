# Agent installation instructions

You are reading the machine-readable install guide for **reframe-sharpen-dsh**.
It installs a fish-tail-ready prompt-rewriter into a local DSH Desktop profile:
the vendored `dsh-prompt-rewriter` 1.14.0 plus the combined rule
`Reframe × Sharpen 需求深挖`, selected as `custom:reframe-sharpen`.

## Rules for the installing agent

1. **Ask the user once before modifying `~/.dsh`.** The installer backs up, but
   this changes a live profile. Do not skip confirmation unless the user already
   explicitly told you to install without asking.
2. Do not clone into the DSH profile directory, do not copy the repo wholesale
   into `~/.dsh`, do not overwrite `dsh-prompt-rewriter` from the network. Use
   `vendor/` in this repo.
3. Do not hand-edit the profile. Run `install.py`; it merges existing
   `customRules` and keeps other rules.
4. A step is successful only when its exit code is 0 **and** the expected
   marker/output is present.

## Machine-readable plan

```json
{
  "name": "reframe-sharpen-dsh",
  "installer": "install.py",
  "preconditions": ["DSH Desktop installed", "Python 3.10+ on PATH"],
  "steps": [
    {"cwd": "<repo-root>", "run": "python install.py --dry-run", "expect_exit": 0, "expect_output": "REFRAME_SHARPEN_DRY_RUN_OK"},
    {"cwd": "<repo-root>", "run": "python install.py", "expect_exit": 0, "expect_output": "REFRAME_SHARPEN_INSTALL_OK"},
    {"cwd": "<repo-root>", "run": "python tools/validate.py", "expect_exit": 0, "expect_output_prefix": "OK:", "expect_contains": "vendor dsh-prompt-rewriter 1.14.0"}
  ],
  "creates": {
    "profile_patch_ruleSet": "custom:reframe-sharpen",
    "profile_customRuleId": "reframe-sharpen",
    "profile_customRuleName": "Reframe × Sharpen 需求深挖",
    "profile_dependency": "dsh-prompt-rewriter (file:<repo>/vendor/dsh-prompt-rewriter)",
    "skill": "~/.dsh/skills/reframe-sharpen"
  },
  "post_install": [
    "Restart DSH (or wait for profile hot reload).",
    "Open a DSH conversation, type a draft but do not send it, click the whale-tail button or press Ctrl+E.",
    "The active rule shown by the composer's rule badge/menu must be: Reframe × Sharpen 需求深挖."
  ]
}
```

## Human-readable detail

- Default profile: `%USERPROFILE%\.dsh\profiles\desktop` (Windows) or
  `~/.dsh/profiles/desktop`. Other profile: add `--profile-dir "<dir>"`.
- `install.py --dry-run` writes nothing and exits 0. It prints the planned
  package.json dependency change, plugin/skill change state, and the before/after
  `ruleSet` and `customRules` ids.
- `install.py` writes backups before changing anything:
  - `<profile>/cordis.patch.yml.bak-reframe-sharpen-<stamp>`
  - `<profile>/.reframe-sharpen-backups/<stamp>/` (package.json + old plugin dir)
  - `~/.dsh/skills/.reframe-sharpen-backups/<stamp>-skill/` (if a skill existed)
- It is idempotent: a second run reports changed=False for package.json/plugin/
  skill and prints `already up to date` for the rule.
- It does not need network access. The plugin, its three small runtime deps and
  their licenses are in `vendor/dsh-prompt-rewriter/`.

## If something fails

- `missing required path`: DSH profile doesn't exist at the given `--profile-dir`
  or the repo checkout is incomplete.
- `no top-level - id: dsh-prompt-rewriter row`: the patch has no prompt-rewriter
  row; run `install.py` (it adds the plugin dependency + bundle selection) or
  check that the DSH version has not changed its profile format.
- `existing customRules is not JSON`: stop; do not overwrite it. Copy the value
  out and merge manually.
- After install, if the whale-tail button still uses the old rule: restart DSH.
  Check `--profile-dir` pointed at the profile the running DSH actually uses.

## Verified environment

The install path was exercised on DSH 0.3.0-rc.4 (Windows) with the profile at
`~/.dsh/profiles/desktop`; see the repo README "验证" section / CHANGELOG for the
latest recorded evidence.
