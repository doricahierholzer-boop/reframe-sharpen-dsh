# Reframe × Sharpen for DSH

把“说不清、要求偏浅”的需求，按需收成一张能执行、也能验收的任务单。

给 [DeepSeek Harness](https://deepseek-harness.github.io/) 的一个小套装：**1 个技能 + 1 条合并版 `dsh-prompt-rewriter` 规则**（`Reframe × Sharpen 需求深挖`）。装好后**点输入框右侧的鲸鱼尾巴（或 `Ctrl+E`）就直接用它**，不用先在规则菜单里挑模式。

它改写了 Cursor [pstack](https://github.com/cursor/plugins/tree/main/pstack) 的 `/reframe`、`/sharpen` 两页，并吸收了 pstack / cursor-team-kit 里“验收要外部证据”的做法。**不是完整的 pstack 移植**，只保留需求入口这一小块。

## 它做什么

| 模式 | 什么时候用 | 产出 |
|---|---|---|
| **Reframe** | 想法有了，但说不清业内怎么叫、边界在哪 | 消歧；会改变做法的术语；有依据的改写需求 |
| **Sharpen** | 方向定了，但方案浅、验收虚 | 高手多查什么、一手输入、具体方法、可复核验收 |
| 按需补充 | 有具体信号才用 | 验收证据包、最小实验、改动前影响面、决策流水账 |

合并版规则自己判：说法模糊 → Reframe；方向已定但浅 → Sharpen；两者都缺 → 先 Reframe 再 Sharpen；已经清楚的小任务 → 原样返回 `UNCHANGED`。**不该用**：改错字、跑已知命令、修一处明确 bug。

## 快速上手（装到别人的 DSH 里）

前提：DSH 已安装 [`huaguoxingkong/dsh-prompt-rewriter`](https://github.com/huaguoxingkong/dsh-prompt-rewriter)（就是带鲸鱼尾巴的「提示词增强」插件）。

在本仓库根目录运行：

```powershell
python install.py --dry-run   # 先看会改什么
python install.py
```

这个脚本一次做完三件事：

1. 把 `skill/reframe-sharpen/` 复制到 `~/.dsh/skills/reframe-sharpen/`（DSH 技能）；
2. 把合并版规则写进 desktop profile 的 `dsh-prompt-rewriter`（写前备份 `cordis.patch.yml`）；
3. 把 `ruleSet` 设为 `custom:reframe-sharpen` —— **之后点鲸鱼尾巴 / `Ctrl+E` 直接就是它**，不用先按 `Ctrl+J` 选。

装完回到 DSH 输入框，写草稿 → 点鲸鱼尾巴（或按 `Ctrl+E`）。它只替换输入框文字，**不会发送**。`Ctrl+J` 菜单里也可以切回别的规则。

- 自定义 profile：`python install.py --profile-dir "…/profiles/desktop"`；看全部参数：`python install.py --help`。
- 只想手动装：复制 `skill/reframe-sharpen/` 到 `~/.dsh/skills/`，把 `rewriter-rules/custom-rules.json` 整段贴进 **设置 → 提示词增强 → 自定义规则**，再把增强规则选成 **Reframe × Sharpen 需求深挖**。
- 安装脚本会把现有 `customRules` 替换成这一条（写前留 `cordis.patch.yml` 备份）；若你已手动加过别的自定义规则，先合并，别直接跑。
- 想在对话里用到能读文件、开链接的版本：说「用 reframe-sharpen 技能对这段需求做 Reframe，材料在 …，只改写不执行」。

> 输入框规则是单次模型调用，**没有网页工具**，只能依据草稿、输入框附件和对话。外部事实只能标「待核」。要读仓库、打开链接核实，用技能版。

## 里面有什么

| 路径 | 内容 |
|---|---|
| `install.py` | 一条命令装好技能 + 合并规则，并把鲸鱼尾巴的默认规则设成它 |
| `skill/reframe-sharpen/SKILL.md` | 主技能：路由、硬规矩、Reframe、Sharpen、验收证据、影响面、任务单骨架 |
| `skill/reframe-sharpen/references/` | 验收检查单、最小实验、影响面清单、决策流水账、示例、试点评分表 |
| `rewriter-rules/reframe-sharpen.md` | **合并版**输入框规则正文（Reframe + Sharpen 自动分流） |
| `rewriter-rules/custom-rules.json` | 上面这条规则的 JSON（当前就 1 条） |
| `rewriter-rules/install.py`、`build.py` | 写 profile / 从 md 重建 JSON |
| `rewriter-rules/legacy/` | v0.2 的两条分模式旧规则，仅供参照，不再安装 |
| `CHANGELOG.md`、`THIRD_PARTY_NOTICES.md` | 版本记录与上游署名 |

`python rewriter-rules/build.py` 从 `rewriter-rules/reframe-sharpen.md` 重新生成 `custom-rules.json`。

## 边界

- 这是**需求改写 / 验收设计**的提示词资产：不执行任务，不授予权限，也不保证模型效果。
- **尚未做过 A/B/C 对照**，不声称比普通改写好多少。`pilot-scorecard.md` 是拿来验证的模板。
- 来源与许可证见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)；本项目用 MIT。

## License

[MIT](LICENSE) © 2026 Wenxing111
