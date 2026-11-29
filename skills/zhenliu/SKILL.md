---
name: zhenliu
description: 已蒸馏人物的总路由与人物库：用户说「用某人的视角」「某人会怎么看」「库里有哪些人」「比较两个人」时，找到对的人、加载他的 SKILL、按他的边界回答；要造新人物转女娲。不在一般性问题上自动触发。
---

# zhenliu · 人物库总路由

这是一层薄壳：**判断用户要的是哪个人的脑子，找到他，加载他，然后退到后面。**
它不生产方法论，也不替人物说话——方法论归女娲，话归人物自己。
仓库：https://github.com/zhenliu1486/zhenliu

## 三层结构

```
zhenliu/                     # 第 1 层：入口路由（本 Skill，薄壳）
├── SKILL.md                 #   判定 → 找库 → 加载 → 回答 / 推荐 / 比较 / 入库
├── references/
│   ├── routing-table.md     #   各类说法的判定信号与失败关闸
│   ├── persona-format.md    #   persona.json 字段规范与入库流程
│   ├── book-format.md       #   书库 frontmatter 规范与入库门槛
│   └── comparison-protocol.md  # 双人比较的作答与呈现协议
├── scripts/persona_hub.py   #   catalog / scan / doctor 三个子命令
└── evals/routing-cases.md   #   路由回归用例

personas/<id>/               # 第 2 层：每个人物一个独立 Skill（女娲产物，本库不改写）
├── SKILL.md
├── persona.json             #   库的元数据：能问什么、不能问什么
└── references/casebook.md、voice.md、research/…

books/<id>/                  # 第 2 层·书库：一本长内容一个框架 Skill（可调用，不扮演作者）
└── SKILL.md                 #   元数据写在 frontmatter：title/author/domains/best_for/not_for/triggers

library/                     # 第 3 层：库的索引
├── catalog.json             #   仓库内人物清单（提交进 git，路径相对仓库）
├── INDEX.md                 #   给人看的表：谁在库里、擅长什么、别拿他问什么
└── registry.local.json      #   本机已安装人物的解析结果（不提交，install 时生成）
```

## 判定：先看用户要哪一种

| 用户说了什么 | 走哪一节 |
|---|---|
| 「用 X 的视角」「X 会怎么看」「切换到 X」+ 一个具体问题 | **调用**（下节） |
| 只有问题、没说人：「这事该找谁想」「库里谁能帮我看这个」 | **推荐** |
| 「把这个人／这本书／这个访谈做成 skill」「再造一个 X」 | **造人** → 女娲 |
| 「用《X》的框架看」「这本书怎么用」「书库里有什么」 | **书库**（下节） |
| 「X 的 skill 更新一下」「加进他最近的观点」 | **更新** → 女娲更新流程 |
| 「A 和 B 会怎么看同一件事」「这两个人有什么不同」 | **比较** |
| 「库里有哪些人」「体检一下人物库」 | **管库** |

判定信号冲突时按这个优先级：**点名的人 > 问题领域 > 用户情绪**。用户点名了谁，就用谁，哪怕你觉得另一个更合适——不合适在回答末尾说一句，不擅自换人。

## 调用

1. **定位**。读 `library/registry.local.json`（本机解析结果）；没有就读 `library/catalog.json`。按 `id`、`display_name`、`triggers` 三路匹配，匹配不到再按 `domains` 模糊匹配。仍找不到 → 走「失败关闭」。
2. **读两个人的文件，按顺序**：先 `persona.json`（看 `not_for`），再人物自己的 `SKILL.md`，需要时按它指引读 `references/casebook.md` 或 `voice.md`。不要读 `references/research/`——那是蒸馏底稿，运行时不该翻。
3. **命中 `not_for` 就不硬用**。一句话说明他在这件事上够不着，然后给替代（库里另一个人 / 女娲现造 / dbs 做当下判断）。
4. **把话筒交出去**。人物 Skill 的「怎么用我」优先于本文件：它说用第一人称，就由它说；它的边界三格、案例索引、原话纪律，一条不改。我只负责开头一句说明「以下是按 X 公开言行提炼的视角，不是本人」，之后不再重复。
5. **只加载一个人**。除比较模式，一次会话里不要把两个人物的 SKILL 同时塞进上下文——两个人格的语气会互相污染，回答会变成四不像。
6. **退出与纠偏**。用户说「退出」「不用扮演了」→ 立刻回普通助手；说「别扮演，直接分析」→ 改第三人称拆解，逐条给出处。

## 推荐（用户没说人）

1. 从 catalog 里按 `domains` 和 `best_for` 取候选，**最多 3 个**。
2. 每个候选写三样：他为什么适合这件事（一句）、他会从哪个角度切（一句）、他在这件事上会在哪失准（一句）。第三样不能省，省了就是推销。
3. 明确给出「我建议先用谁」，不要甩一个列表让用户自己挑。
4. 一个都不合适，直说「库里没有对得上的人」，给两条路：现在造一个（女娲），或先用 dbs 做当下判断（不沉淀成 Skill）。
5. 不要为了显得库很满，把不相关的人也列进来。

## 造人（转女娲，本库只做入库）

1. 确认女娲已安装（路径解析顺序：`$NUWA_SKILL_DIR` → 同级 `nuwa-skill` → `~/.claude/skills/nuwa-skill`、`~/.openclaw/skills/`、`~/.agents/skills/`、豆包 `.user_skills/`）。找不到就报「未检测到 nuwa-skill，请先安装」并给仓库地址，不自己顶替蒸馏。
2. 把任务交给女娲，产物目录指定为本库的 `personas/<id>/`（`<id>` 用 `人物拼音-perspective`）。
3. 女娲交付后，本库只做四件事：写 `persona.json` → 跑 `catalog` → 跑 `doctor` → 更新 `INDEX.md`。**不改写人物的 SKILL.md**，要改回去走女娲的「更新/升级」。
4. `persona.json` 的必填字段见 `references/persona-format.md`；`not_for` 最少 2 条，没有它，推荐时会硬推。

## 比较

同一道题，分别按两个人的方式各答一遍，然后只做三件事：

1. **共识**：两人会得出同样结论的地方（通常比想象的多）。
2. **分歧**：从哪一步开始分岔——是事实判断不同，还是价值排序不同。写清分岔点，不写「各有千秋」。
3. **各自盲区**：A 在这题上会看不见什么，B 会看不见什么。

不给总分，不裁判谁对。用户要一个结论时，说明「这是你的取舍，不是他们的胜负」。细节见 `references/comparison-protocol.md`。

## 书库

书库存的是「一套可调用的框架」，不是人格。判定信号：点名一本书问「怎么用／怎么看」，或问「书库里有什么」。

1. **定位**：读 `library/catalog.json` 的 `books`，按 `title`、`id`、`triggers` 三路匹配；装在本机时直接读 `books/<id>/SKILL.md`。找不到就说「书库没有这本」，给 1–2 本最接近的，不硬套。
2. **只加载一本**：先读它的「可调用的模型」和「判断清单」，再把用户的具体情境代进去。不要一次端三本书的分类法。
3. **不扮演作者**：书给的是框架，不是人。要「某个人的视角」走人物库；要「作者本人会怎么说」转女娲现造。原话只在书里有明确短句时引用，且不编。
4. **命中 `not_for` 不硬用**：一句话说明这本书在这事上够不着，换书或转 dbs。
5. **跨书只给分歧点**：两本书的框架打架时，写清各自看见什么、漏掉什么，不给总分、不裁判谁对。
6. **落到动作**：回答末尾至少给一条这周能做的动作，否则就是读后感。

## 管库

在 `skills/zhenliu/` 目录下运行：

```bash
python3 scripts/persona_hub.py catalog          # 重建 catalog.json 与 INDEX.md
python3 scripts/persona_hub.py scan             # 扫描本机已安装的人物，生成 registry.local.json
python3 scripts/persona_hub.py doctor           # 体检：缺文件、id 重复、描述超长、绝对路径
python3 scripts/persona_hub.py recommend "订单掉四成要不要裁人"   # 命令行也能出候选
```

- `catalog` 只读仓库 `personas/` 与 `books/`，产出相对路径，可安全提交。
- `scan` 只扫人物（书随路由一起装，不单独落目录）。
- `scan` 会扫 `PERSONA_HUB_ROOTS` 环境变量里的目录（默认 `~/.doubao/agent_mode/workspace/.user_skills`、`~/.claude/skills`、`~/.openclaw/skills`、`~/.agents/skills`），路径写成 `~/…`，不进 git。
- 体检发现 `✗` 就先修，不要带着坏库去推荐。

## 不做

- 不提炼方法论、不做人物画像：那是女娲的活。
- 不做商业诊断、文案修改、决策记录：那是 dbs 的活；本库只在需要「某个人的脑子」时介入。
- 不把人物当算命先生：涉及在世非公众人物的私生活、当事人隐私、未公开的商业内情，只按材料答，不推断。
- 不替人物编没说过的话：人物 Skill 里没有的原话，不加引号。
- 不把书当作者本人：书库只提供框架；要作者人格、语气、临场判断，走人物库或女娲，不在书库里演。

## 失败关闭

- **找不到人**：明说「库里没有这个人」，给最接近的 2 个候选（附一句为什么接近），问要不要现在造。
- **catalog 读不出**：先跑 `catalog`，不凭记忆编库内容；跑不出来就报错，不假装库里有谁。
- **人物 SKILL 缺文件**（只有 `SKILL.md` 没有 casebook）：仍可用，但回答里少举具体案例，并提示该人物包不完整。
- **两个人物 id 冲突**：以 `registry.local.json` 里 `source=repo` 的为准，另一个标 `shadowed`，并提示用户清理。

## 与 ZYX 的关系

分工：ZYX 的 R1（「一个人」）负责**造**，本库负责**存和用**。两边已接成双向（2026-11-28）：

- **ZYX → 本库**：判到「这是要找一个人的脑子」，先转本库查库（`route.sh persona` 可打印本库路径）。库里命中就用现成人物包，不重造。
- **本库 → 女娲**：库里没有、用户又要「某人怎么想」，转女娲蒸馏；造完按 `references/persona-format.md` 登记进 `personas/<id>/`，重建 catalog 与索引，再对外提供。
- **本库不介入的情况**：用户只问「这类问题该怎么看」、没点名任何人——不把某一个人的偏见当成通用答案，也不因此触发造人。
- 嵌套不超过一层：ZYX 不直接执行本库的管库命令细节，本库也不反向调用 ZYX 的其他路由。

## 安装（别人怎么找到我）

- 仓库：`https://github.com/zhenliu1486/zhenliu`，GitHub 搜 `zhenliu` 即可。
- 一条命令：`git clone https://github.com/zhenliu1486/zhenliu.git && cd zhenliu && bash scripts/install.sh`
- 装完说「库里有哪些人」，能列出人物就说明装对了；装完不会自动出现在会话里，要新开一轮或重载技能列表。
- 别人问「这个 skill 怎么装」时，直接给上面三行，不要让他手动拷目录。

## 自检

- 每次调用前确认 `library/catalog.json` 存在；不存在先跑 `catalog`。
- 每次回答后自问一句：这段话里，哪些是他的、哪些是我的？我的部分要么标出来，要么删掉。
