"""P1-1 今日一页纸决策摘要（Grok 独立实现）。

只做「组装与裁剪」，不爬新源。调用方传入已有的 sentiment / sector / index 结构即可。
"""
from __future__ import annotations

from typing import Any


def build_summary(
    *,
    sentiment: dict[str, Any] | None = None,
    sectors_attack: list[str] | None = None,
    sectors_avoid: list[str] | None = None,
    index_lines: list[str] | None = None,
    risk_lines: list[str] | None = None,
    as_of: str | None = None,
) -> dict[str, Any]:
    sent = sentiment or {}
    mood = sent.get("mood") or sent.get("label") or "—"
    score = sent.get("score")
    limit_up = sent.get("limit_up_count")
    bomb_rate = sent.get("bomb_rate")
    promote = sent.get("promote_rate")

    parts = [f"市场状态：{mood}" + (f" {score}" if score is not None else "")]
    tail = []
    if limit_up is not None:
        tail.append(f"涨停 {limit_up}")
    if bomb_rate is not None:
        tail.append(f"炸板率 {bomb_rate}")
    if promote is not None:
        tail.append(f"晋级 {promote}")
    if tail:
        parts[0] += " · " + " · ".join(str(x) for x in tail)

    attack = sectors_attack or []
    avoid = sectors_avoid or []
    lines = [
        parts[0],
        "进攻板块：" + (" / ".join(attack) if attack else "—"),
        "回避：" + (" · ".join(avoid) if avoid else "—"),
    ]
    if index_lines:
        lines.append("指数：" + "；".join(index_lines[:4]))
    if risk_lines:
        lines.append("风险：" + "；".join(risk_lines[:3]))

    return {
        "as_of": as_of,
        "lines": lines,
        "text": "\n".join(lines),
        "mobile_ok": True,
        "disclaimer": "由已有模块字段组装，仅供研究",
    }


def demo_summary() -> dict[str, Any]:
    """无网络时的结构演示（数字为示意）。"""
    return build_summary(
        sentiment={
            "mood": "分歧",
            "score": 76,
            "limit_up_count": 85,
            "bomb_rate": "25.4%",
            "promote_rate": "18.5%",
        },
        sectors_attack=["IT服务", "软件", "计算机设备"],
        sectors_avoid=["汽车整车（空头）", "证券/银行（偏弱）"],
        index_lines=[
            "上证 MA60 下 + Squeeze 空 → 观望",
            "科创50 MA60 上 → 定投观察",
        ],
        risk_lines=["未来5日大额解禁需关注（接入 reference_data 后填充）"],
        as_of="demo",
    )
