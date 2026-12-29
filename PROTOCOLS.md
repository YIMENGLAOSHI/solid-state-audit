# 协议引用（PROTOCOLS）

本仓是 `frontier-watch` 协议体系的**被审计方**，不是协议定义方。协议正文与版本历史在
[frontier-watch](https://github.com/YIMENGLAOSHI/frontier-watch)，本文件只做两件事：声明本仓适用哪些协议、声明本仓对外数字在哪里。

## 1. 适用协议

| 协议 | 名称 | 对本仓的约束力 |
|---|---|---|
| [REPRO-004](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/40-repro-audit.md) | 复现双门 | **强制**。任何"复现/重现"结论须 `reproduced = numeric_match AND execution_audit_passed`；只对数字不对执行，记 `numeric_only`，不得称复现 |
| [STAT-006](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/60-stat-integrity.md) | 统计完整性 | **强制**。多指标对比须报校正方法（Bonferroni/Holm/FDR）；阴性结论须给 MDE；合并结果须报 `I²`；置信度须报 ECE 与分箱 |
| [EVAL-005](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/50-agent-eval.md) | Agent 评估 | **条件强制**。本仓若使用 LLM/Agent 做抽取、判定、评级，须同时报 `pass@k` 与 `pass^k` 及 95% CI |
| [FA-001](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/10-formal-acceptance.md) | 形式化接受 | **条件强制**。本仓若出现形式化验证/机器证明宣称，须给三证与 `trust_anchor` |
| [DATA-003](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/30-synthetic-data-admission.md) | 合成数据准入 | **条件强制**。本仓若引入合成数据，须过六件套准入，禁止未声明用途的合成样本混入评测 |
| [SIM-002](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/20-residual-attribution.md) | 残差三分解 | **条件强制**。本仓若做仿真/外推，须把误差拆为模型形式、参数、状态漂移三层 |

「条件强制」= 触发即强制，未触发须在 `protocols/claims.json` 里显式写 `not_applicable` 及理由；不写视为未声明。

## 2. 对外数字的声明入口

本仓所有对外宣称的量化结论登记在 [protocols/claims.json](protocols/claims.json)。未登记的数字按描述性信息处理，不构成结论。

字段定义见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)。

## 3. CI 门禁

`.github/workflows/protocols.yml` 在每次 push / PR 时调用 `frontier-watch/tools/protocol_check.py`
校验声明文件。退出码 0 通过、1 有警告、2 存在 unsupported。

本地复现：

```bash
python .frontier-watch/tools/protocol_check.py --claims protocols/claims.json --docs .
```

## 4. 反面证据

本仓若产出了被推翻的宣称，须同时登记到 [counter-evidence](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/70-counter-evidence.md) 的格式中：具体数字、可追溯来源、明确失效机制。三者缺一不入库。

## 5. 本仓专属条款

本节声明比上表通用条款更严的本仓内部约束。三条均取自本仓 `protocols/claims.json` 的既有状态，不是抽象要求。

**5.1 来源日期必须精确到日。** 本仓 8 条 claim 中有 4 条 `source_date` 只到月（`solid-vs-lfp-cost-gap`、`install-2027-2.3gwh`、`byd-nail-32c`、`byd-yield-90-or-82`）。通用门禁对此只报 warning，本仓自行收严为红线：`source_date` 必须为 `YYYY-MM-DD`；只到月的条目视为来源不可定位，`can_be_quoted` 必须为 `false`，直到补齐到日。

**5.2 同指标多口径必须分条目登记。** `byd-yield-90-or-82` 记载了同一良率的 90% 与 82% 两个来源口径，`reconciled=false`。本仓收严为：同一指标存在多个来源口径时，每个口径须作为独立 claim 登记并各自标注来源；不得合并成一个区间，不得取中位数；两个条目均须 `reconciled=false` 且 `can_be_quoted=false`。

**5.3 引用标准阈值必须写指标定义。** `gbt43568-full-solid-threshold` 的依据是 GB/T 43568 中「电解液含量 <5% 且失重率 ≤0.5%」的组合口径；`yiwei-no-gb-indicator-disclosure` 记录的是对应指标未披露的情形。本仓收严为：引用任何国家或国际标准的阈值时，必须同时写出标准号与该阈值的指标定义；只写标准号而不写指标定义的，不得作为阈值结论登记。

**5.4 已验证但未满足的告警不靠放宽格式消除。** 上述 4 条月度 `source_date` 在 CI 中稳定输出 warning（退出码 1，不失败）。本仓选择保留告警而不放宽日期格式，因为台账本身只记到月；补齐日期是唯一的消除方式。
