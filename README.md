# Reframe × Sharpen for DSH

**开箱即用的优化版 `dsh-prompt-rewriter`**：仓库自带带鲸鱼尾巴的提示词增强插件本体（上游 1.14.0，未改源码）、合并规则 **`Reframe × Sharpen 需求深挖`** 和 `ruleSet = custom:reframe-sharpen`。装完写草稿，**点鲸鱼尾巴或按 `Ctrl+E` 就直接生效**，不用自己先装 prompt-rewriter，也不用 `Ctrl+J` 选模式。

它改写了 Cursor [pstack](https://github.com/cursor/plugins/tree/main/pstack) 的 `/reframe`、`/sharpen` 两页，并吸收了 pstack / cursor-team-kit 里“验收要外部证据”的做法。不是完整的 pstack 移植。

## 给 Agent：复制这段做安装

> 如果用户让你安装这个仓库：先向用户确认会修改 `~/.dsh` 下的 DSH 配置；然后按顺序执行，全部成功才报告完成。
>
> ```powershell
> cd <repo-root>
> python install.py --dry-run          # 必须 exit 0；看要改哪些文件
> python install.py                     # 必须 exit 0，末行应含 REFRAME_SHARPEN_INSTALL_OK
> python tools/validate.py              # 必须 exit 0，输出以 OK: 开头并含 vendor dsh-prompt-rewriter 1.14.0
> ```
>
> 成功判据：两步 exit 0，`python install.py` 输出含 `REFRAME_SHARPEN_INSTALL_OK`，profile 的 `cordis.patch.yml` 中 `ruleSet` 为 `custom:reframe-sharpen`。然后让用户重启/新开 DSH 对话，在输入框写一句草稿但**不要发送**，点输入框右侧的鲸鱼尾巴（或按 `Ctrl+E`），确认选中的规则是 **Reframe × Sharpen 需求深挖**。
>
> 失败处理：看错误里的文件路径；不要手工删你的 `customRules` 或别组的插件。安装器会合并已有自定义规则、写入前备份。
>
> 完整说明见 [AGENTS.md](AGENTS.md)。

## 给人类：三步

前提：**DSH Desktop 已安装**（它的 profile 在 `~/.dsh/profiles/desktop`），Python 3.10+。不需要预先装 `dsh-prompt-rewriter`，也不需要联网下载（插件与 3 个运行时小依赖都在 `vendor/`）。

```powershell
git clone https://github.com/doricahierholzer-boop/reframe-sharpen-dsh.git
cd reframe-sharpen-dsh
python install.py --dry-run
python install.py
```

重启 DSH（若没自动热重载）→ 打开任意对话 → 在输入框写草稿，**不要发送** → 点输入框右侧的**鲸鱼尾巴**，或按 `Ctrl+E`。只替换输入框文字，不会发送。

- **装成功的样子**：`install.py` exit 0 并打印 `REFRAME_SHARPEN_INSTALL_OK`；`python tools/validate.py` 以 `OK:` 开头并提到 `vendor dsh-prompt-rewriter 1.14.0`。
- **不想重启就生效**：DSH 的 HMR 会监听 profile patch；若没有，重启 DSH 即可。
- **自定义 profile**：`python install.py --profile-dir "…/profiles/desktop"`；看所有参数：`python install.py --help`。
- **不打算安装、只想读**：`python tools/validate.py` 只读检查仓库完整性。

## 它做什么

| 模式 | 什么时候用 | 产出 |
|---|---|---|
| **Reframe** | 想法有了，但说不清业内怎么叫、边界在哪 | 消歧；会改变做法的术语；有依据的改写需求 |
| **Sharpen** | 方向定了，但方案浅、验收虚 | 高手多查什么、一手输入、具体方法、可复核验收 |
| 按需补充 | 有具体信号才用 | 验收证据包、最小实验、改动前影响面、决策流水账 |

合并版规则自己判：说法模糊 → Reframe；方向已定但浅 → Sharpen；两者都缺 → 先 Reframe 再 Sharpen；已经清楚的小任务 → 原样返回 `UNCHANGED`。**不该用**：改错字、跑已知命令、修一处明确 bug。

## 安装器到底改什么

`install.py` 只动当前 profile 和用户技能目录，且写前备份、重复执行不产生改动：

1. `vendor/dsh-prompt-rewriter/`（**上游 1.14.0 的未修改副本**）→ `<profile>/node_modules/dsh-prompt-rewriter`。
2. 在 `<profile>/package.json` 的 `dependencies["dsh-prompt-rewriter"]` 指向仓库的 vendor 目录（`file:`），并把 `dsh-prompt-rewriter` 加入 `dsh.profile.bundles`。
3. 把 `reframe-sharpen` 合并进已有 `customRules`（**保留别人的自定义规则**），并把 `ruleSet` 设为 `custom:reframe-sharpen`。
4. 把 `skill/reframe-sharpen/` 复制到 `~/.dsh/skills/reframe-sharpen/`。

备份位置：`<profile>/cordis.patch.yml.bak-reframe-sharpen-<时间>`、`<profile>/.reframe-sharpen-backups/<时间>/`、以及技能备份 `~/.dsh/skills/.reframe-sharpen-backups/<时间>-skill/`。

> 跑过旧版 v0.2 的人：`install.py` 会保留你其他 customRules，并把旧的两条（`reframe`、`sharpen`）留在列表里（可在设置里停用），当前默认用新的合并规则。

## 仓库内容

| 路径 | 内容 |
|---|---|
| `install.py` | 一条命令：装插件本体 + 合并规则 + 设 `ruleSet` + 装技能；`--dry-run` |
| `AGENTS.md` | 给别的 agent 的机器可读安装步骤与成功判定 |
| `vendor/dsh-prompt-rewriter/` | **未修改的 dsh-prompt-rewriter 1.14.0**（含 `client.js`/`index.js`/locale/README/LICENSE/NOTICE）与 3 个运行时依赖 |
| `vendor/UPSTREAM.md` | 上游来源、版本、npm integrity、SHA-256/SHA-512 与依赖清单 |
| `skill/reframe-sharpen/` | 主技能 + 6 个 references（验收检查单、最小实验、影响面、决策流水账、示例、试点评分表） |
| `rewriter-rules/reframe-sharpen.md` | 合并版输入框规则正文（Reframe + Sharpen 自动分流） |
| `rewriter-rules/custom-rules.json` | 该规则对应的 JSON（当前 1 条） |
| `rewriter-rules/install.py`、`build.py` | 合并规则到 profile / 从 md 重建 JSON |
| `rewriter-rules/legacy/` | v0.2 的两条分模式旧规则，仅参照，不再安装 |
| `THIRD_PARTY_NOTICES.md`、`LICENSE`、`CHANGELOG.md` | 署名、许可证、变更记录 |

## 边界

- 这是**需求改写 / 验收设计**的提示词资产：不执行任务，不授予权限，也不保证模型效果。
- **尚未做过 A/B/C 对照**，不声称比普通改写好多少。`pilot-scorecard.md` 是拿来验证的模板。
- 上游插件 1.14.0 的源码未修改；我们只加了配置（customRules / ruleSet）与 skill。许可与署名见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 和 `vendor/UPSTREAM.md`。

## License

本项目自己的代码与文档：[MIT](LICENSE) © 2026 Wenxing111。
`vendor/dsh-prompt-rewriter/` 是上游 MIT 作品（© 2026 dsh-prompt-rewriter contributors），其 `LICENSE` 和 `NOTICE.md` 原样保留；`NOTICE.md` 里另有 MIT 的鲸尾素材与 DeepSeek 品牌标记的单独声明。
