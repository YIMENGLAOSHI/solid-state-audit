#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""固态电池「量产承诺分级」判定器 v1.0

依据 GB/T 43568-2026（2026-07-01 实施）公开摘录口径：
  - 电解液质量占比 < 5% 且 120 ℃ 真空烘烤 6 h 失重率 <= 0.5% -> 全固态
  - 电解液质量占比 5% ~ 20% -> 混合固液（禁用「半固态/准固态」称谓）
  - 【假设】电解液质量占比 > 20% -> 液态
    （国标公开摘录未覆盖 >20% 区间，此区间按常规锂电口径处理，标【假设】）

判据（S4 立项动作书第 4 条，预注册，不许事后挪）：
  1. 任一关键指标（电解液占比 / 失重率）缺失 -> 判 E0，不得进入分级 A/B；
  2. 至少 3 条独立供应链证据（且证据等级 >= E2）才可判 A；
  3. 其余有完整数据的主张判 B；
  4. 厂商宣称称谓与判据输出不符、或使用禁用称谓 -> 记入 violations。

零依赖（Python 3.8+ 标准库）。CLI 用法见 README。"""

from __future__ import annotations

import argparse
import csv
import json
import sys

# ---- 预注册阈值（GB/T 43568-2026 公开摘录，见 docs/审计方法.md）----
ELECTROLYTE_ALL_SOLID_MAX = 5.0   # 质量占比 %，全固态上限（不含）
ELECTROLYTE_HYBRID_MAX = 20.0    # 质量占比 %，混合固液上限（含）
BAKE_LOSS_ALL_SOLID_MAX = 0.5    # 120 ℃ 真空烘烤 6 h 失重率 %，全固态上限（含）
BAKE_METHOD = "120℃真空烘烤6h"
FORBIDDEN_TERMS = ("半固态", "准固态")
INDEP_EVIDENCE_FOR_A = 3         # 判 A 所需独立供应链证据条数

EVIDENCE_RANK = {"E0": 0, "E1": 1, "E2": 2, "E3": 3, "E4": 4}

CATEGORY_SOLID = "全固态"
CATEGORY_HYBRID = "混合固液"
CATEGORY_LIQUID = "液态"
CATEGORY_UNKNOWN = "无法判定（E0）"


def classify(electrolyte_pct=None, bake_loss_pct=None, claim_category=None,
             evidence_level="E0", independent_evidence_count=0):
    """返回判定结果 dict。缺任一关键指标即 E0，不做插值、不做推断。"""
    violations = []
    notes = []

    # ---- 禁用称谓检查 ----
    if claim_category:
        for term in FORBIDDEN_TERMS:
            if term in claim_category:
                violations.append(f"使用禁用称谓「{term}」（GB/T 43568-2026 不允许）")

    # ---- 关键指标完整性 ----
    missing = []
    if electrolyte_pct is None:
        missing.append("电解液质量占比")
    if bake_loss_pct is None:
        missing.append(f"{BAKE_METHOD}失重率")
    if missing:
        violations.append("关键指标缺失：" + "、".join(missing) + " -> 判 E0，不得进入分级 A/B")
        return {
            "category": CATEGORY_UNKNOWN,
            "category_code": "UNKNOWN",
            "all_solid_qualified": False,
            "claim_grade": "E0",
            "violations": violations,
            "notes": ["厂商未公开国标口径数据；E0 本身是有效审计结论（信息不透明），不是「审计无结果」。"],
        }

    # ---- 三分类 ----
    if electrolyte_pct < ELECTROLYTE_ALL_SOLID_MAX:
        if bake_loss_pct <= BAKE_LOSS_ALL_SOLID_MAX:
            category, code = CATEGORY_SOLID, "SOLID"
        else:
            category, code = "未达标（电解液<5% 但失重率超标）", "BELOW_SOLID"
            violations.append(
                f"电解液 {electrolyte_pct}% < 5% 但失重率 {bake_loss_pct}% > "
                f"{BAKE_LOSS_ALL_SOLID_MAX}%：不达全固态判据")
    elif electrolyte_pct <= ELECTROLYTE_HYBRID_MAX:
        category, code = CATEGORY_HYBRID, "HYBRID"
    else:
        category, code = CATEGORY_LIQUID, "LIQUID"
        notes.append(f"电解液 {electrolyte_pct}% > 20%：判液态系【假设】口径（国标公开摘录未覆盖该区间）")

    all_solid_qualified = (code == "SOLID")

    # ---- 厂商宣称一致性 ----
    if claim_category and category not in claim_category and code != "BELOW_SOLID":
        violations.append(f"宣称「{claim_category}」与判据输出「{category}」不符")
    if claim_category and code == "BELOW_SOLID" and "全固态" in claim_category:
        violations.append(f"宣称「{claim_category}」但不达全固态判据")

    # ---- 证据分级（判据 1/2/3）----
    rank = EVIDENCE_RANK.get(str(evidence_level).upper(), 0)
    if rank >= EVIDENCE_RANK["E2"] and independent_evidence_count >= INDEP_EVIDENCE_FOR_A:
        claim_grade = "A"
    else:
        claim_grade = "B"
        if rank < EVIDENCE_RANK["E2"]:
            notes.append(f"证据等级 {evidence_level} 低于 E2，最高判 B")
        if independent_evidence_count < INDEP_EVIDENCE_FOR_A:
            notes.append(f"独立证据 {independent_evidence_count} 条 < {INDEP_EVIDENCE_FOR_A} 条，最高判 B")

    return {
        "category": category,
        "category_code": code,
        "all_solid_qualified": all_solid_qualified,
        "claim_grade": claim_grade,
        "violations": violations,
        "notes": notes,
    }


def _f(x):
    try:
        return float(x) if x not in (None, "", "NA", "—") else None
    except (TypeError, ValueError):
        return None


def batch_from_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for row in rows:
        result = classify(
            electrolyte_pct=_f(row.get("electrolyte_pct")),
            bake_loss_pct=_f(row.get("bake_loss_pct")),
            claim_category=row.get("claim_category") or None,
            evidence_level=row.get("evidence_level") or "E0",
            independent_evidence_count=int(row.get("independent_evidence_count") or 0),
        )
        out.append({"company": row.get("company"), "claim_date": row.get("claim_date"),
                    "claim_text": row.get("claim_text"), **result})
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="GB/T 43568-2026 固态电池量产承诺分级判定器")
    p.add_argument("--electrolyte", type=float, default=None, help="电解液质量占比 %%")
    p.add_argument("--loss", type=float, default=None, help=f"{BAKE_METHOD}失重率 %%")
    p.add_argument("--claim", default=None, help="厂商宣称称谓（如：全固态）")
    p.add_argument("--evidence", default="E0", help="证据等级 E0-E4（默认 E0）")
    p.add_argument("--indep", type=int, default=0, help="独立供应链证据条数（判 A 需 >=3）")
    p.add_argument("--claims-file", default=None, help="批量模式：台账 CSV 路径")
    args = p.parse_args(argv)

    if args.claims_file:
        results = batch_from_csv(args.claims_file)
    else:
        if args.electrolyte is None and args.loss is None:
            p.error("请提供 --electrolyte/--loss，或使用 --claims-file 批量模式")
        results = [classify(args.electrolyte, args.loss, args.claim, args.evidence, args.indep)]

    json.dump(results, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
