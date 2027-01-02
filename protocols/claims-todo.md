# claims 待登记清单（自动扫描，非结论）

本文件由 `frontier-watch/tools/claim_scan.py` **v0.8.3** 生成，扫描日 2027-01-02。
本次参数：`max_files=14, max_tables=20, schema=on`
**它不是结论，也不判定真伪**——只是把带数字的表述摆出来，让作者决定哪些要登记。

> 版本行的用途：扫描规则变更会改变候选集合（v0.8.2 补量级信号时 13 仓 131 → 160）。
> 清单若由旧版生成，它列出的候选就不完整，而**未列出的数字无法被审阅**。

## 为什么要有这一步

`protocols/claims.json` 为空时，CI 门禁必然通过。这意味着**接入不等于受约束**：
真正的约束从第一条 claim 登记开始。本清单是那个起点。

规则：**未登记进 `claims.json` 的量化表述，对外不构成结论。**

## 扫描范围

本次扫描 3 个 Markdown 文件、1 个表格/JSON 台账文件，共命中 19 条量化表述候选
（Markdown 8 条，台账 11 条）。

台账也算候选，是因为**宣称为不因换了文件格式就不算宣称**。把数字写进 `ledger/*.csv`
或 `registry/*.json` 不会让它消失，只会让只扫 Markdown 的工具漏掉它。

| 位置 | 来源 | 建议 kind | 信号 | 摘录 |
|---|---|---|---|---|
| `docs/审计方法.md:11` | Markdown | stat_test | pct | \| < 5% \| ≤ 0.5% \| **全固态** \| |
| `docs/审计方法.md:12` | Markdown | stat_test | pct | \| < 5% \| > 0.5% \| 未达标（不得称全固态） \| |
| `docs/审计方法.md:13` | Markdown | stat_test | pct | \| 5% – 20% \| （不作要求） \| **混合固液** \| |
| `docs/审计方法.md:14` | Markdown | stat_test | pct | \| > 20% \| （不作要求） \| **液态**【假设】（国标公开摘录未覆盖该区间，按常规锂电口径） \| |
| `docs/审计方法.md:17` | Markdown | stat_test | pct,magnitude | - 标准编制期实测背景（E2）：17 款标称「混合固液」样品失重率 1.68%–10.33%， |
| `docs/审计方法.md:18` | Markdown | stat_test | pct | 真正全固态普遍 <0.3%（scouting N-10-07）——说明失重率判据有实测区分力。 |
| `docs/案例_320进9虚假信息.md:8` | Markdown | stat_test | pct | **「320 家企业仅 9 家通过认证、淘汰率 97.2%」**——声称是对 GB/T 43568-2026 |
| `docs/案例_320进9虚假信息.md:33` | Markdown | stat_test | pct | 1. **主张可定位**：「320 家」「9 家」「97.2%」三个数字使主张精确到可核验； |
| `ledger/claims.csv:2` | 台账 | stat_test | pct | 60Ah 全固态电芯通过中汽研全套车规安全测试：针刺后最高 32℃、-30℃ 放电保持 85%、循环 >10000 次 |
| `ledger/claims.csv:4` | 台账 | stat_test | pct | 全固态中试良率 >90%（另有 82% 口径） |
| `ledger/claims.csv:5` | 台账 | stat_test | pct | 全固态良率目标 Q4 >=90% |
| `ledger/claims.csv:6` | 台账 | stat_test | pct | 全固态中试良率 >90% |
| `ledger/claims.csv:8` | 台账 | stat_test | magnitude | 30Ah 锂金属（氧聚复合）电芯通过国标核验，能量密度 >400 Wh/kg |
| `ledger/claims.csv:9` | 台账 | stat_test | magnitude | 首个按新国标量产下线的固态电池（260-480 Wh/kg） |
| `ledger/claims.csv:10` | 台账 | stat_test | mult,money | 全固态电芯 1.6-2.2 元/Wh vs 磷酸铁锂 0.39-0.5 元/Wh（差 3-5 倍） |
| `ledger/claims.csv:11` | 台账 | stat_test | magnitude | 2027 全年装机预计约 2.3 GWh（对比 2026 半固态约 82 GWh）；丰田量产推迟至 2028 |
| `ledger/claims.csv:12` | 台账 | stat_test | pct | GB/T 43568-2026 实施：电解液 <5% 且 120℃真空烘烤 6h 失重率 <=0.5% 才能称全固态；5-20% 统一称混合固液；禁用半固态/准固态 |
| `ledger/claims.csv:13` | 台账 | stat_test | pct,magnitude | 17 款标称混合固液样品失重率 1.68%-10.33%；真正全固态普遍 <0.3% |
| `ledger/claims.csv:14` | 台账 | stat_test | pct | 「320 家企业仅 9 家通过认证、淘汰率 97.2%」 |


## 怎么处理每一条

三种处置，选一种写进 `protocols/claims.json`：

| 处置 | 含义 | 示例 |
|---|---|---|
| 登记为 claim | 这是对外结论，需满足协议字段 | `{"id": "...", "kind": "stat_test", "evidence": "docs/RESULTS.md", ...}` |
| 标 `kind: general` | 是描述性数字，不构成结论 | 阈值、预算、参数设定 |
| 从文档删除 | 既不是结论又不该保留 | 无来源的漂亮数字 |

字段要求见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)，
阈值依据见 [docs/91-field-calibration.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/91-field-calibration.md)。

**来自台账的候选**多一道工序：台账是自有权威记录，`protocols/claims.json` 只是门禁桥接。
桥接时不要复制台账全文，只登记那些**对外会被人引用**的行；台账其余行留在原地，
但它们同样受这条约束：未桥接 = 对外不构成结论。

## 建议 kind 的局限

自动给出的 `agent_eval` / `stat_test` 只是按上下文词猜的：

- 猜成 `agent_eval` 但本仓没有 k 次重复试验 → 应改 `stat_test` 或 `general`
- 猜成 `stat_test` 但其实是预注册阈值 → 应改 `general`

## 扫描器的已知漏报与误报

- **漏**：中文数字（"三倍""一半"）、区间表述（"60 到 80"）、表格跨行的数值
- **漏**：纯数值列（如 `energy_density_wh_kg=400`）没有百分号或倍数时抓不到，需人工看台账
- **误**：预注册判据表里的阈值、预算表里的金额、审计判据（如 `≥20%` 是判据不是结果）
- **误**：`data/*.json` 类原始采集数据里的统计量，不是本仓宣称

清单里出现不等于有问题；清单里不出现也不等于没问题。

**位置带 ⚠ 前缀的**：该路径在仓库文件树里不存在。登记前必须换成仓库内真实路径，否则 `evidence` 会指向不存在的文件，门禁无法核对。

## 当前状态

19 条候选，**均未登记**。在登记之前，本仓的量化结论对外不成立。

