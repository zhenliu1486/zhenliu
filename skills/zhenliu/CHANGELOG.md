# CHANGELOG

## v0.2.2 — 2026-11-28

库藏继续加厚，路由层不变。

- `matsushita-perspective` 升到 v0.2.1：补入《洞察人心》第二页。
- 新增案例卡 **C15**：当场下放审批权、费用总部兜底（案例总数 15）。
- 「生成发展」补一条证据：「体制僵化＝照搬了不适用的制度前提」；启发式「预算不是天花板」补上政府预算与企业预算的区分。
- 新增回归用例 E9（制度照搬），女娲机检全项通过。

## v0.2.1 — 2026-11-28

库藏更新，路由层不变。

- `matsushita-perspective` 升到 v0.2.0：补入用户提供的《洞察人心》中文版书页三段。
- 新增两条启发式：**预算不是天花板**、**做到八十分就交出去**；新增第 6 条常见误读「留余裕≠抠死预算」。
- 新增 `personas/matsushita-perspective/evals/cases.md`（E1–E8 人物级回归）。
- 一手来源增至 12/21，女娲机检全项通过。

## v0.2.0 — 2026-11-28

改名，为了「一句话找到并安装」。

- 仓库与入口 Skill 由 `persona-hub` 统一改名为 **`zhenliu`**（仓库：`zhenliu1486/zhenliu`）。
- 安装目录变为 `<skills>/zhenliu/`，安装脚本、README、路径引用同步更新。
- README 增加「一句话安装」与「给 AI Agent 的安装协议」，别人说「找 zhenliu 这个 skill 并安装」即可完成。
- `install.sh` 末尾提示「新开一轮对话说库里有哪些人」用于验证。

## v0.1.0 — 2026-11-28

初版。

- 新增 `zhenliu` 薄壳路由：点名调用 / 无点名推荐 / 造人衔接 / 双人比较 / 管库五个入口。
- 新增 `persona.json` 元数据规范（`not_for` 为入库硬门槛）。
- 新增 `persona_hub.py` 四个子命令：`catalog` / `scan` / `doctor` / `recommend`。
- 新增 `scripts/install.sh`：一键装路由 + 全部人物，自动生成本机索引并体检。
- 首个库藏：`matsushita-perspective`（松下幸之助，女娲 v2.0.2 蒸馏，14 张案例卡，未独立盲评）。
