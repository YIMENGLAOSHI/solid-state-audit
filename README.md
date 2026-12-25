# 固态电池「量产承诺分级」审计 v1.0

> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

> 状态：**RUNNING（执行线，第一批 S4）** ｜ 启动：2026-12-22
> 来源：[`garden-feasibility/scouting`](https://github.com/YIMENGLAOSHI/garden-feasibility) 赛道 10 · Score 4 · Rank 1
> 纪律：所有主张标 E0–E4 与来源日期；无口径 = E0；禁止跨口径比较；不申请专利、不持权益。

## 一句话

按 **GB/T 43568-2026**（2026-07-01 实施）把厂商的「全固态」宣称变成**可机判的三分类 + 证据分级**，
并把「320 进 9」这类 AI 假新闻做成可证伪案例——零硬件、纯公开信息。

## 为什么立项（三门已过）

- **证据门**：国标首次给出可量化判据（电解液占比 + 烘烤失重率），审计从主观判断变为可执行；
- **缺口门**：良率/寿命/成本仍无公开 E2（G1），且新增虚假信息治理靶子（N-10-08）；
- **交付门**：第一阶段纯公开文档即可交付，无需电芯实物。

## 交付物

| 路径 | 内容 |
|---|---|
| [`tools/solid_state_classifier.py`](tools/solid_state_classifier.py) | 判定器：输入电解液占比/失重率 → 全固态/混合固液/液态 + A/B/E0 分级 + 违规清单 |
| [`ledger/claims.csv`](ledger/claims.csv) | 六厂商（宁德/比亚迪/国轩/亿纬/太蓝/巨湾）+ 行业主张台账，逐条带来源与 E 级 |
| [`docs/案例_320进9虚假信息.md`](docs/案例_320进9虚假信息.md) | 可证伪案例：传播链 + 官方辟谣 + 方法可复用 |
| [`docs/审计方法.md`](docs/审计方法.md) | 判定口径、分级判据（预注册）、字段口径、边界 |

## 复跑（零依赖）

```bash
# 单条判定
python tools/solid_state_classifier.py --electrolyte 3.2 --loss 0.28 \
    --claim 全固态 --evidence E2 --indep 3

# 台账批量判定（预期：多数厂商落入 E0——信息不透明是结论，不是失败）
python tools/solid_state_classifier.py --claims-file ledger/claims.csv

# 测试
python -m unittest discover tests -v
```

要求 Python 3.8+，无第三方依赖。

## 预期结果（预先声明，防误读）

**厂商普遍不披露失重率/电解液占比 → 大量主张将判 E0。这是有效审计结论
（「信息不透明」），不是「审计无结果」。** 少数通过国标核验声明（太蓝、巨湾）记为
「有核验、数据完整性 E0」，与「车规安全测试 ≠ 国标核验」（比亚迪）严格分开。

## 边界

1. 纯公开信息审计，不接触实物、不做测量（E4 不适用）。
2. 不构成投资建议、法律意见或认证结论。
3. 判定阈值预注册于 `docs/审计方法.md`，变更须 append-only 勘误，不许事后挪。
4. 账号统一策略：无偿公开模板，不申请专利、不持权益。
