# persona.json 规范与入库流程

每个 `personas/<id>/` 都要有一个 `persona.json`。它是库的索引卡：不写它，推荐时会硬推，比较时会拿错人。

## 1. 最小可用字段

```json
{
  "id": "matsushita-perspective",
  "display_name": "松下幸之助",
  "version": "0.1.0",
  "summary": "一句话：他最独特的看问题方式",
  "domains": ["企业经营与使命", "定价与产能规划"],
  "best_for": ["新产品怎么倒推价格与产能"],
  "not_for": ["需要精确财务建模的场合", "平台网络效应类生意"],
  "triggers": ["用松下幸之助的视角", "松下会怎么看"],
  "entry": "SKILL.md",
  "path": "personas/matsushita-perspective"
}
```

## 2. 完整字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | 目录名，`人物拼音-perspective`；全库唯一 |
| `display_name` | 是 | 中文名，路由时先按它匹配 |
| `version` | 是 | 与 SKILL.md 里的版本同步，改版就加 |
| `summary` | 是 | ≤40 字，一句话定位 |
| `domains` | 是 | 3–8 个，是「领域」不是「性格」 |
| `best_for` | 是 | 3–8 条，写成用户会问的问题形态 |
| `not_for` | 是 | **至少 2 条**，写他会失准的场合；没有它就不给入库 |
| `triggers` | 是 | 3–6 条，用户可能说的原话 |
| `era` | 否 | 生卒年或活跃年代；跨时代问题靠它判断 |
| `distilled_at` | 否 | 蒸馏日期 |
| `distiller` | 否 | 用的哪个蒸馏器与版本（默认 nuwa-skill） |
| `verification` | 否 | `quality_check`（pass/fail）、`independent_blind_test`（true/false）、`holdouts`（件数） |
| `stats` | 否 | `case_count`、`move_count`、`model_count`、`primary_source_ratio` |
| `status` | 否 | `active`（默认）／`deprecated`／`shadowed` |
| `entry` / `casebook` / `voice` | 否 | 相对人物目录的文件名 |
| `path` | 是 | 相对仓库根的路径 |

## 3. 入库流程（女娲交付之后）

1. **落目录**：`personas/<id>/`，确认里面有 `SKILL.md`、`references/casebook.md`、`references/voice.md`、`references/research/`。
2. **写 `persona.json`**：照上面填；`not_for` 至少 2 条，宁可写窄不写空。
3. **重建索引**：`python3 scripts/persona_hub.py catalog`。产出 `library/catalog.json` 与 `library/INDEX.md`。
4. **体检**：`python3 scripts/persona_hub.py doctor`。有 `✗` 先修，别提交。
5. **发布（可选）**：`git add -A && git commit -m "feat(persona): 新增 X" && git tag personas-x-vX.Y.Z`。
6. **同步本机**：`bash scripts/install.sh`，再 `scan`。

## 4. 命名与版本

- `id` 用拼音，不用英文名（`matsushita` 而不是 `konosuke`），避免同音与重名。
- 一个人只允许一个 id。同一人的不同侧面，用同一个 SKILL 的多节承载，不拆成两个包。
- 版本：新增人物不算改版；人物自己的 SKILL 内容改了，`persona.json` 与 `CHANGELOG.md` 同步加号。
- 废弃：不删目录，`status` 改 `deprecated`，在 `INDEX.md` 里标灰；推荐时自动跳过。

## 5. 什么人物该入库

- 有稳定的一手材料（著作、访谈、决策记录），能撑起 12 张以上案例卡。
- 他的判断跨领域复现，不是只在一个行业管用。
- 有边界：能写清 `not_for`。写不出边界的，是偶像不是工具，不入库。

## 6. 什么人物不该入库

- 纯流量网红、材料几乎全是二手短视频：蒸馏出来是模仿秀。
- 用户自己的熟人、在世非公众人物：涉及隐私与本人意愿，除非用户提供素材并明确授权。
- 只想要「名人名言库」：那用检索，不用人物 Skill。
