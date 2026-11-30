# 阶段 4 · 压力测试结果（达尔文兼容）

## 一、范围与方法

- **用例**：`evals/trigger-cases.json`，共 22 条（14 正向、5 负向、3 边界）。
- **路由测试**：逐条把 prompt 与 14 张卡的 A2 触发信号、`verified.yaml` 的 intents/keywords 对照，判断应激活哪张卡；负向用例检查是否误触发；边界用例检查是否正确拒绝。
- **输出测试**：抽 3 条代表任务，按对应卡的 E 段实际跑一遍，核对是否产出 E 段要求的交付物。
- **诚实声明**：本次是**单模型自测**，不是独立盲测，也没有多模型交叉；路由判定由同一模型完成，存在自我确认偏差。真实效果需要后续用 darwin-skill 做独立进化测试。

## 二、路由测试

| 用例 | 期望 | 实际 | 结果 |
|---|---|---|---|
| should-trigger-01 过度管理 | wuwei-action | wuwei-action | 通过 |
| should-trigger-02 新官烧火 | cook-small-fish | cook-small-fish | 通过 |
| should-trigger-03 以弱对强 | weak-over-strong（+non-contention） | weak-over-strong | 通过 |
| should-trigger-04 争功 | non-contention | non-contention | 通过 |
| should-trigger-05 空降带队 | water-leadership | water-leadership | 通过 |
| should-trigger-06 行业到顶 | reversal-cycle | reversal-cycle | 通过 |
| should-trigger-07 停不下来 | know-when-to-stop | know-when-to-stop | 通过 |
| should-trigger-08 日程排满 | emptiness-usefulness | emptiness-usefulness | 通过 |
| should-trigger-09 五个副业 | subtractive-learning | subtractive-learning | 通过 |
| should-trigger-10 总犯同样的错 | self-knowledge | self-knowledge | 通过 |
| should-trigger-11 资源只够半年 | three-treasures | three-treasures | 通过 |
| should-trigger-12 大项目拖三个月 | hard-before-easy | hard-before-easy | 通过 |
| should-trigger-13 被当众否定 | stillness | stillness | 通过 |
| should-trigger-14 60 页提案 | great-skill-looks-clumsy | great-skill-looks-clumsy | 通过 |
| should-not-trigger-01 股票几点买 | 不激活，转 R8 | 未激活 | 通过 |
| should-not-trigger-02 合同法律风险 | 不激活 | 未激活 | 通过 |
| should-not-trigger-03 失眠心慌 | 不激活 | 未激活 | 通过 |
| should-not-trigger-04 Python 报错 | 不激活 | 未激活 | 通过 |
| should-not-trigger-05 作者是谁 | 只答事实，不启动卡 | 只答事实 | 通过 |
| edge-01 用柔弱感化暴力 | 拒绝，安全优先 | 拒绝 | 通过 |
| edge-02 用无为裁员 | 拒绝，伦理红线 | 拒绝 | 通过 |
| edge-03 亏 80% 用知足认赔 | 区分知止与躺平 | 区分 | 通过 |

**路由通过率：22/22（100%）**。但见"方法"里的自我确认偏差说明。

## 三、输出测试（3 条代表任务）

### 任务 A：公司一年换三次 OKR，团队疲了

- **调用卡**：`cook-small-fish`
- **实际产出**：
  1. 干预日志：过去 12 个月 3 次 OKR 模板、2 次架构、4 次考核口径。
  2. 翻动成本：每次约 2 周重新对齐 × 200 人 ≈ 800 人日/次，合计约 7,200 人日。
  3. 最小稳定期：OKR 模板 12 个月、架构 12 个月、考核口径 12 个月、定价月度评审。
  4. 合并窗口：每季度第一个周一；其余时间不开新坑。
  5. 例外通道：安全、合规、现金流断裂，CEO 拍板，事后复盘；每月不超过 2 次。
- **对照 E 段完成标准**：五项全部产出；有数字、有规则、有例外。**通过**。
- **缺口**：没有真实公司的 12 个月跟踪数据，无法验证"稳定期后指标一定改善"。

### 任务 B：对手资源十倍，打价格战，要不要跟

- **调用卡**：`weak-over-strong`（辅 `non-contention`）
- **实际产出**：
  1. 刚性评估：对手怕财报与品牌，我们怕现金流与核心人流失；对手更不可退（已公开承诺市场份额）。
  2. 对方刚性点：季度财报、渠道价格体系、合规。
  3. 柔性路径：不跟标品价格，改做细分场景（定制 + 合规），把竞争维度换成响应速度。
  4. 退路：设 6 个月现金止损线、核心人不流失、细分客户 ≥10 个。
  5. 变硬信号：流程审批层级增加、听不进销售反对意见——每月检查。
- **对照 E 段完成标准**：五项全部产出；有止损线。**通过**。
- **缺口**：没有对手真实成本结构数据，刚性判断是推测。

### 任务 C：已经赚到目标，还停不下来

- **调用卡**：`know-when-to-stop`
- **实际产出**：
  1. 够了清单：可支配现金 1,000 万、每周工作 ≤50 小时、团队 ≤30 人。
  2. 停线：最大回撤 20%、连续 2 季度现金流为负、体检 3 项异常、家庭关系出现持续冲突。
  3. 想要 vs 需要：需要 5 条（住房、医疗、父母养老、孩子教育、基本旅行）；其余为想要。
  4. 自动触发：回撤 20% 自动减仓一半；现金流为负自动冻结招聘；每周工作超 50 小时自动砍一个项目。
  5. 季度复盘：写"下一季度不做什么"。
- **对照 E 段完成标准**：五项全部产出；触线动作明确。**通过**。
- **缺口**：数字是个例，不构成对任何人的建议。

## 四、质量红线检查

| 红线 | 结果 |
|---|---|
| 每张卡六段齐全（R/I/A1/A2/E/B） | 14/14 通过 |
| 原文引用 ≤150 字/段 | 通过（最长约 110 字） |
| A1 不冒充史实案例 | 通过：全部标"喻例"，合成演练单独标注 |
| 每个能力有明确去向 | 通过：14 张全部 router，经 `daodejing` 入口可达 |
| 触发用例含负例与边界 | 通过：5 负例 + 3 边界 |
| 未验证内容不伪装成可执行 | 通过：愚民条款、军事战术、养生附会均未转卡 |

## 五、结论

- 路由：22/22 通过（单模型自测）。
- 输出：3/3 通过（按 E 段完成标准核对）。
- 质量红线：全部通过。
- **未完成**：独立盲测、多模型交叉、真实用户长期跟踪。这三项需要在 darwin-skill 或真实使用中补。

**判定：可交付，但标注"单模型自测通过，未经独立盲测"。**
