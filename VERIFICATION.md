# Verification record — 2026-12-31

Environment: DSH **0.3.0-rc.4** (Windows), desktop profile
`~/.dsh/profiles/desktop`; repo `reframe-sharpen-dsh`; installer at this commit.
This is a record of what was actually observed, including what is **not** verified.

## Passed

| Check | Evidence | Verdict |
|---|---|---|
| Repo sanity | `python tools/validate.py` → `OK: 1 rule, skill + 6 references, vendor dsh-prompt-rewriter 1.14.0` | VERIFIED |
| Vendored plugin identity | `vendor/dsh-prompt-rewriter/package.json` name/version = `dsh-prompt-rewriter` / `1.14.0`; npm tarball SHA-256 `1c2968af…5273a`; npm integrity in `vendor/UPSTREAM.md`; LICENSE/NOTICE/AUTHORS present | VERIFIED |
| Clean-profile install | Synthetic profile copied from desktop `package.json` with `dsh-prompt-rewriter` dependency + bundle removed, and `cordis.patch.yml` copied from DSH's fresh-file template (comments + `[]`). `python install.py --profile-dir … --skill-dir …` → exit 0, `REFRAME_SHARPEN_INSTALL_OK`; package dependency = `file:<repo>/vendor/dsh-prompt-rewriter`; bundle listed; `node_modules/dsh-prompt-rewriter` present; patch `ruleSet=custom:reframe-sharpen`; skill copied | VERIFIED |
| Idempotency | Second `install.py` on the synthetic profile → exit 0, `changed=False` for package/plugin/skill and `already up to date` for the rule | VERIFIED |
| Existing customRules preserved | Scratch profile had custom rule `other`; after `rewriter-rules/install.py` the list was `['other','reframe-sharpen']`, ruleSet = `custom:reframe-sharpen`; a rerun was a no-op | VERIFIED |
| Live profile | `python install.py` on the real desktop profile upgraded `dsh-prompt-rewriter` 1.13.0 → vendored 1.14.0, left `ruleSet=custom:reframe-sharpen`, JSON round-trip via YAML | VERIFIED |
| Whale-tail rule badge | After typing a draft in DSH, the composer tree shows `Button "当前规则集：Reframe × Sharpen 需求深挖"` and the whale-tail button `"把草稿改写得更清楚，保留你的原始要求"` | VERIFIED |
| Whale-tail click invokes the enhancer | Clicked that button with the real UI. Its state changed to `"正在用当前模型增强提示词，点击可停止"` → the button is wired to the current (merged) rule. | VERIFIED (mechanism) |

## Not verified / blocked

| Check | What happened | Verdict |
|---|---|---|
| Rewritten text follows the new rule | The actual model call failed in the long session with `DeepSeek Messages transport failed`; in a fresh conversation with the `token:deepseek-v4.1-flash-1214` model it returned `402 TOKEN_PACK_INSUFFICIENT` (Token 包可用余量不足). A temporary switch of the enhancer to `devsail/deepseek-v4.1-flash-1214-free` also ended in `TOKEN_PACK_INSUFFICIENT`; the temporary setting was reverted. No rewritten text was produced, so "output matches the Reframe/Sharpen structure" could not be observed. | **INCONCLUSIVE** (external model quota/transport; not a config failure) |
| Other-agent automatic install in a real session | `AGENTS.md` + README commands are static; the clean-profile commands were run by us, not by a second independent agent reading only the repo. | **INCONCLUSIVE** until a second agent runs it |
| Public repo / anonymous access | After `PATCH /repos/... {"private":false}`: API returned `visibility=public`; anonymous `raw.githubusercontent.com/.../main/README.md`, `install.py`, `AGENTS.md`, `VERIFICATION.md`, `vendor/dsh-prompt-rewriter/package.json` all returned HTTP 200; `git -c credential.helper= ls-remote` with `GIT_TERMINAL_PROMPT=0` returned `29ff455…` for `refs/heads/main`; HTML page 200 | VERIFIED |

## How to finish the one open UI check

With token budget available, in DSH: type a fuzzy draft, click the whale-tail button (or
`Ctrl+E`), and confirm the composer is replaced by a Chinese task brief with
`关键概念` / `验收证据` sections (or `UNCHANGED` for an already-clear draft). The selected
rule label must read `Reframe × Sharpen 需求深挖`.

Temporary enhancer-model pins used only for this test were removed; the profile has
only `ruleSet` + `customRules` for the prompt-rewriter row again.
