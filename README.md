# Persona Hub · 人物库总路由

一个薄壳路由 Skill + 一个可增长的人物库。思路和 [ZYX](https://github.com/zhenliu1486/ZYX)、[dbs](https://github.com/dontbesilent2025/dbskill) 一样：**入口只判断、只转发，方法论放在各自的独立 Skill 里。**

区别是它只管一件事——**这次该用谁的脑子。**
用户说「用松下的视角」「库里谁能帮我看这个」「A 和 B 会怎么看」，它找到人、加载那个人物自己的 SKILL、按那个人的边界回答，然后把话筒交出去；库里没有，就转女娲现造，造完入库。

## 仓库结构

```
persona-hub/
├── skills/
│   └── persona-hub/              # 第 1 层：入口路由（薄壳，不含方法论）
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
├── library/                      # 第 3 层：索引
│   ├── catalog.json              #   提交进 git 的清单（相对路径）
│   └── INDEX.md                  #   给人看的表
├── scripts/install.sh            # 一键安装 + 自动扫描 + 体检
└── docs/design.md                # 设计取舍与边界
```

## 安装

```bash
git clone https://github.com/zhenliu1486/persona-hub.git
cd persona-hub
bash scripts/install.sh                 # 自动选宿主目录
bash scripts/install.sh --dir ~/.claude/skills
bash scripts/install.sh --list-hosts
```

装完即用。人物包会作为兄弟目录装进去（`persona-hub` 与 `matsushita-perspective` 同级），索引自动生成本机版本。

## 怎么用

| 说法 | 会发生什么 |
|---|---|
| 「用松下幸之助的视角，这个代餐定 39 元贵不贵」 | 加载 `matsushita-perspective`，先问普通人的钱包与品质服务，调 C02/C04 |
| 「订单掉四成，该找谁想？」 | 从库里按 `best_for` 出 1–3 个候选，附「他会在哪失准」 |
| 「库里有哪些人」 | 读 `library/INDEX.md`，列表 + 每个人别拿来问什么 |
| 「把稻盛和夫也做进来」 | 转女娲蒸馏，产物落 `personas/inamori-perspective/`，回来入库 |
| 「松下和稻盛会怎么看同一件事」 | 两次独立作答 → 共识 / 分歧 / 各自盲区 → 不排名 |
| 「体检一下人物库」 | `persona_hub.py doctor` |

## 人物库怎么长大

1. **造**：用女娲（nuwa-skill）蒸馏，产物目录指定为 `personas/<拼音>-perspective/`。
2. **写卡**：照 `references/persona-format.md` 写 `persona.json`，`not_for` 至少 2 条。
3. **建索引**：`python3 skills/persona-hub/scripts/persona_hub.py catalog`。
4. **体检**：`... doctor`，✗ 修完再提交。
5. **发布**：`git add -A && git commit && git tag personas-<id>-vX.Y.Z`。

## 命令

```bash
cd skills/persona-hub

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

ZYX 的 R1（「一个人」）负责**造**，本库负责**存和用**。ZYX 判定「这是要找一个人的脑子」时可以转给本库；本库判定「库里没有、要新造」时转回女娲。两边都不嵌套超过一层。

## 当前库藏

| 人物 | 一句话 | 出来时间 |
|---|---|---|
| 松下幸之助 | 先定使命再倒推价格与组织，任何环节留一成余裕 | 2026-11-28 |

## License

MIT
