# R3 深度版：一本书怎么从框架卡升级成能力包

框架卡（`depth: card`）是本库自写的 5 模型速览；深度版（`depth: r3`）走仓颉 RIA-TV++，产出可执行能力卡。两者同一个目录，深度版多出 `capabilities/`、`references/`、`evals/`。

## 1. 入口条件（缺一不可）

| 条件 | 要求 |
|---|---|
| 文字稿 | TXT / MD / EPUB / PDF，**完整版**，不是书摘或二手解读 |
| 元信息 | 书名、作者、版次、译者、出版年（影响引注与页码） |
| 使用目的 | `single`（学习/查阅，先推荐）或 `pack`（接日常工作流、跨书组合） |
| 试点 | 第一次先做 1 本，跑通再排队 |

没有文字稿就停下要，**不凭记忆拆书**——这是仓颉的硬规矩，也是本库的。

## 2. 流水线（仓颉 v2.5，RIA-TV++）

工作目录：`work/<slug>/`（仓颉的 `books/<slug>/`），每阶段写 `PIPELINE_STATE.md`，中断可续跑。

| 阶段 | 动作 | 产出 | 人工确认 |
|---|---|---|---|
| 0 | Adler 四步：结构 / 解释 / 批判 / 应用 | `BOOK_OVERVIEW.md` | ★ 骨架对不对 |
| 1 | 5 路并行提取：框架、原则、案例、反例、术语 | `candidates/*.md` | — |
| 1.5 | 三重验证：来源充分 / 可执行 / 任务增益 | `verified.md`、`rejected/`、`coverage-audit.md` | ★ 四类分流确认 |
| 1.6 | 晋级门：独立意图/契约/运行/复用/评测 | `destinations.json` | 软预算入口 ≤8 |
| 2 | RIA++ 六段能力卡 | `.cangjie/capabilities/cards/*.md` | — |
| 3 | Zettelkasten 互链 + 术语 | `GLOSSARY.md`、`also_read` | — |
| 4 | Darwin 式压测：触发 + 输出实跑 | `evals/`、`test-results.md` | — |
| 5 | 编译 + 精华长文 | `DIGEST.md`、编译产物 | ★ 交付确认 |

环境自检：`python3 ~/.claude/skills/cangjie-skill/scripts/cangjie.py doctor`。
编译：`python3 .../cangjie.py compile --bundle work/<slug>/.cangjie/capabilities --out <目录> --output auto`。

## 3. 合入书库（本库的确定性动作）

```
books/<id>/
├── SKILL.md                  # 重写为入口：按问题选卡 + 边界 + 来源
├── capabilities/<slug>.md    # 从 .cangjie/capabilities/cards/ 平移，正文不改
├── references/
│   ├── book-overview.md      # 阶段 0
│   ├── glossary.md           # 阶段 3
│   ├── digest.md             # 阶段 5
│   └── source-and-license.md # 底稿来源、许可、验收记录
└── evals/
    ├── trigger-cases.json    # Darwin 兼容用例
    └── test-results.md       # 压测结果
```

入口 frontmatter 追加：

```yaml
version: 0.2.0
depth: r3
capabilities: 19
source: 底稿说明（文件、字数、日期）
```

然后 `catalog` → `doctor` → `install.sh` → 提交。`INDEX.md` 的「深度」列会显示 `R3·19 卡`。

## 4. 质量红线

1. 每个能力过完三重验证，未过的进 `rejected/` 并写理由。
2. 每张卡六段齐全；A1 没有原书案例时如实标注，合成演练不冒充书中事实。
3. 原文引用 ≤150 字/段（英文 ≤100 词/段），标章节。
4. 压测要真跑代表任务并核对输出，不能用「会调用」替代「做得对」。
5. `coverage-audit.md` 里，原书关键任务必须有候选与明确去向；有缺口只能交付标注范围的草稿。

## 5. 成本参考

| 篇幅 | 预计 |
|---|---|
| 5 千字（如《道德经》） | 1 小时左右 |
| 10 万字 | 2–3 小时 |
| 20–30 万字 | 4–6 小时 |

时间主要花在两处人工确认（阶段 0 骨架、阶段 1.5 分流）和阶段 4 的实跑。

## 6. 当前进度

- **《纳瓦尔宝典》**：已接入 R3 深度版（19 卡，来自仓颉官方示例，2026-08-01 完成）。
- **《道德经》**：已接入 R3 深度版（14 卡，2026-11-30 完成；底稿通行本 81 章、6,754 字；22 条路由 + 3 条输出压测，单模型自测）。
- **其余 28 本**：仍是框架卡，等文字稿逐本升级。
