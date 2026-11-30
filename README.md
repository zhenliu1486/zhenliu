# zhenliu · 人物库与书库总路由

一个薄壳路由 Skill + 一个可增长的库：**人物**回答「该用谁的脑子」，**书**回答「该用哪套框架」。和 [ZYX](https://github.com/zhenliu1486/ZYX)、[dbs](https://github.com/dontbesilent2025/dbskill) 同一套思路：**入口只判断、只转发，方法论放在各自的独立 Skill 里。**

它只回答一件事——**这次该用谁的脑子、哪套框架。**
说「用松下的视角」，它找到人、加载那个人物自己的 SKILL、按那个人的边界回答，然后把话筒交出去；库里没有，就转女娲现造，造完入库。
说「用《纳瓦尔宝典》的框架看我这门生意」，它找到书、加载那本书的模型与判断清单，落到动作；书库没有，就说没有，不硬套。

## 一句话安装

在豆包 / Claude / Codex 里直接说：

> 帮我在 GitHub 上找 zhenliu 这个 skill 并且安装

等价于：

```bash
git clone https://github.com/zhenliu1486/zhenliu.git
cd zhenliu && bash scripts/install.sh
```

装完**新开一轮对话**再说「库里有哪些人」——能列出人物就说明装对了。

## 给 AI Agent 的安装协议

如果你是被派来装这个仓库的 Agent，按顺序做，不要自由发挥：

1. `git clone https://github.com/zhenliu1486/zhenliu.git`
2. `cd zhenliu && bash scripts/install.sh`（不带参数时自动挑宿主目录；要指定就加 `--dir <skills 目录>`）
3. 看输出：应当出现「✓ 已装：zhenliu + N 位人物 + M 本书」和「结构没问题」
4. 若提示找不到宿主目录，按 `--list-hosts` 的输出选一个已存在的，再跑一次
5. 不要手动逐个拷目录，不要改人物包内容，不要把 `personas/` 拆开装

装完的结构：`<skills 目录>/zhenliu/` 与 `<skills 目录>/<人物 id>/` 同级。

## 仓库结构

```
zhenliu/
├── skills/
│   └── zhenliu/                  # 第 1 层：入口路由（薄壳，不含方法论）
│       ├── SKILL.md              #   判定 → 找库 → 加载 → 调用/推荐/比较/入库
│       ├── references/
│       │   ├── routing-table.md          # 入口信号、冲突裁决、失败关闸
│       │   ├── persona-format.md         # persona.json 规范与入库流程
│       │   └── comparison-protocol.md    # 双人比较的作答与呈现协议
│       ├── scripts/persona_hub.py        # catalog / scan / doctor / recommend
│       └── evals/routing-cases.md        # 路由回归用例
├── personas/                     # 第 2 层：人物库（每人一个独立视角 Skill）
│   └── matsushita-perspective/
│       ├── SKILL.md
│       ├── persona.json          #   能问什么、别拿他问什么
│       ├── FIDELITY.md
│       └── references/           #   casebook / voice / research 底稿
├── books/                        # 第 2 层·书库（一本长内容一个 Skill）
│   └── naval-baodian/
│       ├── SKILL.md              #   入口：按问题选卡、边界、来源
│       ├── capabilities/         #   R3 深度版才有的 RIA++ 能力卡
│       ├── references/           #   整书理解、术语、精华长文、来源许可
│       └── evals/                #   Darwin 兼容用例与压测结果
├── library/                      # 第 3 层：索引
│   ├── catalog.json              #   提交进 git 的清单（人物 + 书，相对路径）
│   └── INDEX.md                  #   给人看的表：人物一张、书一张
├── scripts/install.sh            # 一键安装 + 自动扫描 + 体检
└── docs/design.md                # 设计取舍与边界
```

## 怎么用

| 说法 | 会发生什么 |
|---|---|
| 「用松下幸之助的视角，这个代餐定 39 元贵不贵」 | 加载 `matsushita-perspective`，先问普通人的钱包与品质服务，调 C02/C04 |
| 「订单掉四成，该找谁想？」 | 从库里按 `best_for` 出 1–3 个候选，附「他会在哪失准」 |
| 「库里有哪些人」 | 读 `library/INDEX.md`，列表 + 每个人别拿来问什么 |
| 「把稻盛和夫也做进来」 | 转女娲蒸馏，产物落 `personas/inamori-perspective/`，回来入库 |
| 「A 和 B 会怎么看同一件事」 | 两次独立作答 → 共识 / 分歧 / 各自盲区 → 不排名 |
| 「用《原子习惯》的框架看我总早起失败」 | 加载 `books/yuanzi-xiguan`，按习惯回路 + 身份认同给动作 |
| 「有没有讲定价的书」 | 按 `books` 的 domains / best_for 出 1–3 本，附「这本书会在哪失准」 |
| 「用纳瓦尔看我要不要辞职」 | 深度版：选 `productize-yourself` 或 `wealth-structure` 一张卡，照 E 段执行 |
| 「体检一下人物库」 | `persona_hub.py doctor` |

## 人物库怎么长大

1. **造**：用女娲（nuwa-skill）蒸馏，产物目录指定为 `personas/<拼音>-perspective/`。
2. **写卡**：照 `references/persona-format.md` 写 `persona.json`，`not_for` 至少 2 条。
3. **建索引**：`python3 skills/zhenliu/scripts/persona_hub.py catalog`。
4. **体检**：`... doctor`，✗ 修完再提交。
5. **发布**：`git add -A && git commit && git tag vX.Y.Z`。

## 命令

```bash
cd skills/zhenliu

python3 scripts/persona_hub.py catalog                    # 重建 catalog.json + INDEX.md
python3 scripts/persona_hub.py scan                       # 扫本机已装人物
python3 scripts/persona_hub.py doctor                     # 体检
python3 scripts/persona_hub.py recommend "要不要裁员"      # 命令行出候选
```

扫描根目录默认 `~/.doubao/agent_mode/workspace/.user_skills`、`~/.claude/skills`、`~/.openclaw/skills`、`~/.agents/skills`，可用 `PERSONA_HUB_ROOTS` 或 `--root` 覆盖。

## 库的原则

- **一人一个包**：同一个人的不同侧面写在同一个 SKILL 的多节里，不拆成两个包，避免路由时互相抢。
- **必须有边界**：`not_for` 写不出两条的人物不入库——那是偶像，不是工具。
- **不改写人物**：路由层不动人物 SKILL 一个字；要改回女娲走「更新/升级」。
- **不做裁判**：比较模式只给共识、分歧、盲区，不给总分。
- **不编原话**：人物材料里没有的话，不加引号。

## 和 ZYX 的关系

ZYX 的 R1（「一个人」）负责**造**，本库负责**存和用**。两边已接成双向（zyx v1.7.1）：

- ZYX 判到「这是要找一个人的脑子」，先转本库查库（`bash zyx/scripts/route.sh persona` 打印本库路径）；**库里有就不重造**。
- 库里没有、用户又要「某人怎么想」，转女娲蒸馏；造完回库登记，重建 catalog 与索引。
- 只问「这类问题怎么看」、没点名任何人，本库不介入——不把某个人的偏见当通用答案。
- 两边都不嵌套超过一层。

## 当前库藏

**人物（1 位）**

| 人物 | 一句话 | 出来时间 |
|---|---|---|
| 松下幸之助 | 先定使命再倒推价格与组织，任何环节留一成余裕 | 2026-11-28 |

> 2026-11-28 补入《洞察人心》中文版四页：预算不是天花板、80 分借 20 分、以热忱识人；当场下放审批权、费用总部兜底（C15）；价格要接受市场校准（104 页）；制度不能替代产品、客户时间成本（108 页）；拒绝客户饭局的三段式话术（125–126 页）；盛情难却时降规格、远道例外；反对亏本出口、经营者当催促者（128 页）；派常务出海考察、分两栏记（C16，138–139 页）；五年工资超欧洲的目标（C17，158–159 页）；管理语言随规模换挡（164 页）；知识与诀窍分开（169 页）；不喜欢这份工作就换岗（C18，174–175 页）；玩乐的界在客户互推（183 页）；易子而教、三年学徒（184–185 页）；古董商式自测、95% 无出处（194 页）。persona v0.3.4，18 张案例卡。

**书（30 本，v0.3.7 首批入库，2026-11-29）**

| 类 | 书目 |
|---|---|
| 认知与决策（6） | 纳瓦尔宝典、对赌、失控、金字塔原理、学会提问、精要主义 |
| 商业、资本与博弈（6） | 从0到1、金钱心理学、周期、置身事内、定位、门口的野蛮人 |
| 历史、周期与权力（6） | 君主论、乌合之众、乡土中国、叫魂、大国的兴衰、丝绸之路 |
| 科学、技术与未来（6） | 自私的基因、科学革命的结构、复杂、算法之美、奇点临近、生命3.0 |
| 人性、心智与破局（6） | 黑客与画家、史蒂夫·乔布斯传、被讨厌的勇气、原子习惯、深度工作、道德经 |

每本的完整一张表（一句话、适合问、别拿它问、深度）见 `library/INDEX.md`。书只有框架，不扮演作者：要「作者本人的判断」，走人物库或女娲。

**深度版**：《纳瓦尔宝典》19 张卡（仓颉官方示例，财富结构、具体知识、杠杆、判断力、幸福与心智）；《道德经》14 张卡（本库跑完 R3，周期反转、知足知止、无为、柔弱不争、留白减法、自知与表达）。每张卡都有原文依据、书内喻例、执行步骤与完成标准。其余 28 本仍是框架卡，拿到文字稿后逐本升级，流程见 `skills/zhenliu/references/r3-book-pipeline.md`。

## License

MIT
