# 来源、许可与验收记录

## 这套深度版从哪来

- **底稿**：cangjie-skill 仓库自带的官方示例 `books/naval-almanack-skill/`，其源文件为 240KB 中文文字稿（2863 行），2026-08-01 由仓颉 RIA-TV++ 流水线跑完。
- **完成度**：阶段 0–5 全部完成；126 条候选 → 19 条通过三重验证（7 条淘汰）；19 张能力卡；19/19 压测通过。
- **许可**：cangjie-skill 为 MIT License（Copyright © 2026）。本目录保留其卡片正文与结构，未做语义改写。
- **本库做了什么**：只做收纳、分组、路由与索引；把 19 张卡从 `.cangjie/capabilities/cards/` 平移到 `capabilities/`，把整书理解、术语、长文放到 `references/`，把验收材料放到 `evals/`。没有改一个字。

## 引注纪律

- 卡片里的「R 原文」逐字引用不超过 150 字/段，并标注章节或主题。
- 不把卡片里的转述当成原话；引用时区分「书里写的」与「本库总结的」。
- 需要核对原文时，回到用户自己的文字稿；本库不提供全书电子文本。

## 文件对应

| 本库路径 | 上游文件 | 说明 |
|---|---|---|
| `capabilities/*.md` | `.cangjie/capabilities/cards/*.md` | 19 张 RIA++ 能力卡，正文逐字保留 |
| `references/book-overview.md` | `BOOK_OVERVIEW.md` | Adler 四步整书理解 |
| `references/glossary.md` | `GLOSSARY.md` | 全书术语词典 |
| `references/digest.md` | `DIGEST.md` | 面向读者的精华长文 |
| `evals/trigger-cases.json` | `acceptance/test-prompts.json` | Darwin 兼容触发用例 |
| `evals/test-results.md` | `acceptance/test-results.md` | 压测结果 |

## 已知局限

- 上游压测为降级自测（单会话完成），分数偏乐观；没有做独立盲评。
- 19 张卡覆盖的是「方法论」，不是全书逐章摘要；原书的访谈背景、个人故事大量未收录。
- 若后续拿到同一版本的完整文字稿，可用仓颉的 `update` 流程登记新来源并做 diff，不必重跑全书。

## 版本

- `0.1.0`：框架版（本库自写，5 个模型）。
- `0.2.0`：R3 深度版（接入上游 19 卡）。
