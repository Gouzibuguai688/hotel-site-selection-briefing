#!/usr/bin/env python3
"""Generate a site-feasibility brief markdown from structured YAML or JSON input.

Fills the seven-module skeleton used by tier1-hotel-dev-brief
(first-tier city hotel site / feasibility briefing toolkit).
Does NOT invent market data: empty fields become「待填写」.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load_input(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    if suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ImportError as exc:
            raise SystemExit(
                "读取 YAML 需要 PyYAML。请执行: pip install -r requirements.txt\n"
                "或改用 JSON 输入（见 samples/sample-input.json）。"
            ) from exc
        data = yaml.safe_load(text)
    elif suffix == ".json":
        data = json.loads(text)
    else:
        raise SystemExit(f"不支持的文件类型: {suffix}（请用 .yaml / .yml / .json）")
    if not isinstance(data, dict):
        raise SystemExit("输入根节点必须是对象/字典")
    return data


def g(data: dict[str, Any], *keys: str, default: str = "待填写") -> str:
    cur: Any = data
    for key in keys:
        if not isinstance(cur, dict) or key not in cur:
            return default
        cur = cur[key]
    if cur is None or cur == "":
        return default
    if isinstance(cur, (list, dict)):
        return default
    return str(cur)


def glist(data: dict[str, Any], *keys: str) -> list[Any]:
    cur: Any = data
    for key in keys:
        if not isinstance(cur, dict) or key not in cur:
            return []
        cur = cur[key]
    return cur if isinstance(cur, list) else []


def bullets(items: list[Any], empty: str = "- （无）") -> str:
    cleaned = [str(x).strip() for x in items if str(x).strip()]
    if not cleaned:
        return empty
    return "\n".join(f"- {x}" for x in cleaned)


def render(data: dict[str, Any]) -> str:
    # competitors table
    comp_rows = []
    for row in glist(data, "competition", "competitors"):
        if not isinstance(row, dict):
            continue
        comp_rows.append(
            "| {name} | {tier} | {distance} | {rooms} | {notes} |".format(
                name=row.get("name") or "待填写",
                tier=row.get("tier") or "待填写",
                distance=row.get("distance") or "待填写",
                rooms=row.get("rooms") or "待填写",
                notes=row.get("notes") or "",
            )
        )
    comp_table = (
        "| 名称 | 档次 | 距离 | 约客房数 | 备注 |\n|------|------|------|----------|------|\n"
        + "\n".join(comp_rows)
        if comp_rows
        else "| （无） |  |  |  |  |\n|------|------|------|----------|------|"
    )

    # traffic nodes
    node_rows = []
    for row in glist(data, "traffic", "nodes"):
        if not isinstance(row, dict):
            continue
        node_rows.append(
            "| {type} | {name} | {access} |".format(
                type=row.get("type") or "待填写",
                name=row.get("name") or "待填写",
                access=row.get("access") or "待填写",
            )
        )
    node_table = (
        "| 类型 | 名称 | 到达 |\n|------|------|------|\n" + "\n".join(node_rows)
        if node_rows
        else "| （无） |  |  |\n|------|------|------|"
    )

    # demand segments
    seg_rows = []
    for row in glist(data, "demand_mix", "segments"):
        if not isinstance(row, dict):
            continue
        seg_rows.append(
            "| {rank} | {name} | {basis} |".format(
                rank=row.get("rank") if row.get("rank") is not None else "待填写",
                name=row.get("name") or "待填写",
                basis=row.get("basis") or "待填写",
            )
        )
    seg_table = (
        "| 排序 | 客群 | 依据 |\n|------|------|------|\n" + "\n".join(seg_rows)
        if seg_rows
        else "| （无） |  |  |\n|------|------|------|"
    )

    # open questions
    q_rows = []
    for row in glist(data, "open_questions"):
        if not isinstance(row, dict):
            continue
        q_rows.append(
            "| {id} | {question} | {module} | 开放 |".format(
                id=row.get("id") or "Q?",
                question=row.get("question") or "待填写",
                module=row.get("module") or "待填写",
            )
        )
    q_table = (
        "| ID | 问题 | 模块 | 状态 |\n|----|------|------|------|\n" + "\n".join(q_rows)
        if q_rows
        else "| （无） |  |  |  |\n|----|------|------|------|"
    )

    choice = g(data, "feasibility", "choice", default=g(data, "meta", "conclusion"))
    flags = {
        "建议推进": "[x]" if choice == "建议推进" else "[ ]",
        "建议观望": "[x]" if choice == "建议观望" else "[ ]",
        "建议放弃": "[x]" if choice == "建议放弃" else "[ ]",
    }

    demand_drivers = glist(data, "market_location", "demand_drivers")
    assumptions = glist(data, "feasibility", "assumptions") or glist(
        data, "summary", "key_assumptions"
    )
    risks = glist(data, "feasibility", "risks") or glist(data, "summary", "top_risks")
    next_steps = glist(data, "summary", "next_steps")

    lifecycle_note = g(data, "summary", "lifecycle_note", default="")
    if lifecycle_note == "待填写":
        # fall back to structured lifecycle fields if present
        life_bits = []
        for key, label in (
            ("invest", "投"),
            ("finance", "融"),
            ("build", "建"),
            ("operate", "管"),
            ("exit", "退"),
        ):
            val = g(data, "feasibility", "lifecycle", key, default="")
            if val and val != "待填写":
                life_bits.append(f"{label}={val}")
        lifecycle_note = "；".join(life_bits) if life_bits else "待填写"

    parts = [
        "# 选址可行性简报（脚本生成稿）· 一线城市",
        "",
        "> 由 `scripts/generate_brief.py` 根据结构化输入生成。空字段为「待填写」。",
        "> 请人工核对后，按 `docs/methodology.md` 补证据与版本号。脚本不编造市场数据。",
        "",
        f"| 项目暂定名 | {g(data, 'meta', 'project_name')} |",
        f"| 城市 / 片区 | {g(data, 'meta', 'city_district')} |",
        f"| 地址或坐标 | {g(data, 'meta', 'address_or_coords')} |",
        f"| 物业形态 | {g(data, 'meta', 'property_type')} |",
        f"| 踏勘日期 | {g(data, 'meta', 'visit_date')} |",
        f"| 简报撰写人 | {g(data, 'meta', 'author')} |",
        f"| 简报版本 | {g(data, 'meta', 'version')} |",
        f"| 结论 | {choice} |",
        "",
        "---",
        "",
        "## 一页摘要",
        "",
        f"- **结论**：{choice}",
        f"- **一句话理由**：{g(data, 'summary', 'one_liner')}",
        "- **关键假设**：",
        bullets(assumptions),
        "- **主要风险**：",
        bullets(risks),
        f"- **投融建管退一句话**：{lifecycle_note}",
        "- **下一步**：",
        bullets(next_steps),
        "",
        "---",
        "",
        "## 01 市场与区位",
        "",
        f"- 城市角色：{g(data, 'market_location', 'city_role')}",
        f"- 片区角色：{g(data, 'market_location', 'district_role')}",
        "- 需求驱动：",
        bullets(demand_drivers),
        f"- 地块区位逻辑：{g(data, 'market_location', 'site_logic')}",
        f"- 时间结构 / 特殊因素：{g(data, 'market_location', 'season_notes')}",
        f"- **本模块结论**：{g(data, 'market_location', 'module_conclusion')}",
        "",
        "## 02 竞争与供给",
        "",
        f"- 分析半径：{g(data, 'competition', 'radius')}",
        "",
        comp_table,
        "",
        f"- 在建/拟建：{g(data, 'competition', 'pipeline')}",
        f"- **本模块结论**：{g(data, 'competition', 'module_conclusion')}",
        "",
        "## 03 流量与可达性",
        "",
        node_table,
        "",
        f"- 到达体验：{g(data, 'traffic', 'arrival_notes')}",
        f"- 拉力点：{g(data, 'traffic', 'pull_points')}",
        f"- **本模块结论**：{g(data, 'traffic', 'module_conclusion')}",
        "",
        "## 04 客源结构",
        "",
        seg_table,
        "",
        f"- 渠道备注：{g(data, 'demand_mix', 'channel_notes')}",
        f"- **本模块结论**：{g(data, 'demand_mix', 'module_conclusion')}",
        "",
        "## 05 品牌与产品匹配",
        "",
        f"- 拟档次带：{g(data, 'brand_fit', 'target_tier')}",
        f"- 候选品牌/产品线：{g(data, 'brand_fit', 'candidates')}",
        f"- 缺口与代价：{g(data, 'brand_fit', 'gaps')}",
        f"- **本模块结论**：{g(data, 'brand_fit', 'module_conclusion')}",
        "",
        "## 06 可行性判断与风险",
        "",
        f"- {flags['建议推进']} **建议推进**",
        f"- {flags['建议观望']} **建议观望**",
        f"- {flags['建议放弃']} **建议放弃**",
        "",
        f"**结论陈述**：{g(data, 'feasibility', 'rationale')}",
        "",
        f"**投融建管退**：{lifecycle_note}",
        "",
        "**关键假设**：",
        bullets(assumptions),
        "",
        "**主要风险**：",
        bullets(risks),
        "",
        "**建议下一步**：",
        bullets(next_steps),
        "",
        "## 07 待核实问题",
        "",
        q_table,
        "",
    ]
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="从 YAML/JSON 生成一线城市酒店选址可行性简报 Markdown（不编造数据）"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="结构化输入路径（.yaml / .yml / .json）",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="输出 Markdown 路径（默认打印到 stdout）",
    )
    args = parser.parse_args()
    if not args.input.is_file():
        raise SystemExit(f"找不到输入文件: {args.input}")

    data = load_input(args.input)
    md = render(data)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(md, encoding="utf-8")
        print(f"已写入: {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(md)


if __name__ == "__main__":
    main()
