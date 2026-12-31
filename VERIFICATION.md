# Verification record — 2026-12-31

Environment: DSH **0.3.0-rc.4** (Windows), desktop profile
`~/.dsh/profiles/desktop`; repo `reframe-sharpen-dsh`.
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
| Whale-tail click invokes the enhancer | Clicked that button with the real UI. Its state changed to `"正在用当前模型增强提示词，点击可停止"` | VERIFIED |
| **Whale-tail end-to-end output** | After restoring the default model (a relay script had changed it to a DevSail relay token; restored to `provider: deepseek-account`, `model: deepseek-flash`, `reasoningEffort: max` from the 12-27 backup), a new conversation showed `DeepSeek-V4.1-Flash Max`. Typed the fuzzy draft about an AI-assistant status panel, clicked the whale-tail. The composer was replaced (3305 chars) with a Chinese task brief containing `## 目标（不改范围）`, `## 关键概念（Reframe）`, `## 一手输入`, `## 做法与顺序`, `## 最小实验`, `## 验收证据`, `## 需要用户先决定`, `## 不做 / 权限 / 回退`; the rule badge stayed `Reframe × Sharpen 需求深挖`; the button became `"回退到增强前的提示词（也可以按 Ctrl+Z）"`. | **VERIFIED** |
| Public repo / anonymous access | After `PATCH /repos/... {"private":false}`: API returned `visibility=public`; anonymous `raw.githubusercontent.com/.../main/README.md`, `install.py`, `AGENTS.md`, `VERIFICATION.md`, `vendor/dsh-prompt-rewriter/package.json` all returned HTTP 200; `git -c credential.helper= ls-remote` with `GIT_TERMINAL_PROMPT=0` returned the remote `main` hash; HTML page 200 | VERIFIED |

## Not verified / blocked

| Check | What happened | Verdict |
|---|---|---|
| `UNCHANGED` small-task sample | The fuzzy-draft end-to-end case succeeded. A second, clearly-scoped sample was not completed in the UI (the automation click hit a transient element-coordinates error; the following turn hit ACCOUNT_QUOTA). The rule text handles `UNCHANGED`, but this was not observed live. | **INCONCLUSIVE** |
| Other-agent automatic install in a real session | `AGENTS.md` + README commands are static; the clean-profile commands were run by us, not by a second independent agent reading only the repo. | **INCONCLUSIVE** until a second agent runs it |

## Notes

- Earlier model errors (`DeepSeek Messages transport failed`, `402 TOKEN_PACK_INSUFFICIENT`) were caused by the default model pointing at a DevSail relay after another script changed it. After restoring the pre-relay `agent-default-model` config, the whale-tail rewrite succeeded as recorded above.
- Temporary enhancer-model pins used during debugging were removed; the prompt-rewriter row is back to only `ruleSet` + `customRules`.
- To re-run the remaining checks: type a clearly-scoped small draft and confirm the composer stays `UNCHANGED`; ask an independent agent to follow `AGENTS.md` in a fresh profile.
