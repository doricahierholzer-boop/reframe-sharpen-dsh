# Reframe × Sharpen for DSH

把“说不清、要求偏浅”的需求，按需收成一张能执行、也能验收的任务单。

给 [DeepSeek Harness](https://deepseek-harness.github.io/) 的一个小套装：**1 个按需技能 `reframe-sharpen` + 2 条 `dsh-prompt-rewriter` 自定义规则 + 几张检查单**。

它改写了 Cursor [pstack](https://github.com/cursor/plugins/tree/main/pstack) 的 `/reframe`、`/sharpen` 两页，并吸收了 pstack / cursor-team-kit 里“验收要外部证据”的做法。**不是完整的 pstack 移植**，只保留需求入口这一小块。

## 它做什么

| 模式 | 什么时候用 | 产出 |
|---|---|---|
| **Reframe** | 想法有了，但说不清业内怎么叫、边界在哪 | 消歧；会改变做法的术语；有依据的改写需求 |
| **Sharpen** | 方向定了，但方案浅、验收虚 | 高手多查什么、一手输入、具体方法、可复核验收 |
| 按需补充 | 有具体信号才用 | 验收证据包、最小实验、改动前影响面、决策流水账 |

**不该用**：改错字、跑已知命令、修一处明确 bug。清晰的小任务直接做；`reframe-sharpen` 是手动按需技能，不常驻、不自动触发。

## 快速上手

### 1）装 DSH 技能（推荐，能读文件 / 开链接）

把 `skill/reframe-sharpen/` 整个目录复制到 DSH 全局技能目录：

- Windows: `%USERPROFILE%\.dsh\skills\reframe-sharpen\`
- macOS / Linux: `~/.dsh/skills/reframe-sharpen/`

（也可以放到项目的 `.dsh/skills/`。）DSH 会扫描 `<root>/<name>/SKILL.md` 并自动刷新技能目录。然后在对话里说：

> 用 reframe-sharpen 技能对这段需求做 Reframe，材料在 …，只改写不执行：…
>
> 帮我 Sharpen 这个已经定好范围的任务，只出任务单，等我确认。

### 2）输入框一键改写（配合 `dsh-prompt-rewriter`）

前提：DSH 里已经安装 [`huaguoxingkong/dsh-prompt-rewriter`](https://github.com/huaguoxingkong/dsh-prompt-rewriter)。

把 `rewriter-rules/custom-rules.json` 整段粘进 **设置 → 提示词增强 → 自定义规则**；或者跑安装脚本（会先备份，默认只改 Windows DSH Desktop 的 `~/.dsh/profiles/desktop/cordis.patch.yml`，不动当前选中的规则）：

```powershell
python rewriter-rules/install.py --dry-run
python rewriter-rules/install.py
```

之后在输入框写草稿 → `Ctrl+J` 选 **Reframe 需求重构** 或 **Sharpen 需求深化** → `Ctrl+E`（或点鲸鱼尾巴）。它只替换输入框文字，**不会发送**。

> 输入框规则是单次模型调用，**没有网页工具**，只能依据草稿、输入框附件和对话。外部事实只能标「待核」。要读仓库、打开链接核实，用上面的技能版。

## 里面有什么

| 路径 | 内容 |
|---|---|
| `skill/reframe-sharpen/SKILL.md` | 主技能：路由、硬规矩、Reframe、Sharpen、验收证据、影响面、任务单骨架 |
| `skill/reframe-sharpen/references/acceptance-checklist.md` | 验收证据检查单（可证伪结论 / 对照 / 真实产物 / 判词） |
| `.../minimal-experiment.md` | 最小实验卡 |
| `.../blast-radius-checklist.md` | 改动共享接口 / 数据 / 配置前的影响面清单 |
| `.../decision-log.tsv` | 决策流水账模板 |
| `.../example-orca.md` | 一个从 Reframe 到 Sharpen 的示例（教学示例，不是已部署） |
| `.../pilot-scorecard.md` | 3 样本 × A/B/C 的试点评分表：**模板，尚未执行** |
| `rewriter-rules/` | 两条输入框规则正文、`custom-rules.json`、构建与安装脚本 |
| `CHANGELOG.md`、`THIRD_PARTY_NOTICES.md` | 版本记录与上游署名 |

`python rewriter-rules/build.py` 从两份 `.md` 重新生成 `custom-rules.json`。

## 边界

- 这是**需求改写 / 验收设计**的提示词资产：不执行任务，不授予权限，也不保证模型效果。
- **尚未做过 A/B/C 对照**，不声称比普通改写好多少。`pilot-scorecard.md` 是拿来验证的模板。
- 来源与许可证见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)；本项目用 MIT。

## License

[MIT](LICENSE) © 2026 Wenxing111
