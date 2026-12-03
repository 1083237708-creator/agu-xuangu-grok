"""P1-2 评分三句可解释性（Grok 独立实现）。

在已有分项结果上生成 explain[3]，不重新打分。
"""
from __future__ import annotations

from typing import Any


def explain_score(parts: dict[str, Any]) -> list[str]:
    """parts 示例字段：

    pattern_hits: list[str]
    pattern_bias: 'long'|'short'|'neutral'
    tech_score: float
    tech_drivers: list[str]  # 如 ["RSI 回升", "MACD 金叉"]
    theory_bias: str
    theory_note: str
    structure_note: str  # 美股可用
    """
    # 形态
    hits = parts.get("pattern_hits") or []
    pb = parts.get("pattern_bias") or "neutral"
    if hits:
        line1 = f"形态：命中 {', '.join(str(h) for h in hits[:3])}（偏向 {pb}）"
    else:
        line1 = f"形态：无明显经典形态，偏向 {pb}"

    # 技术
    drivers = parts.get("tech_drivers") or []
    ts = parts.get("tech_score")
    if drivers:
        line2 = f"技术：{'; '.join(str(d) for d in drivers[:3])}" + (
            f"（技术分 {ts}）" if ts is not None else ""
        )
    else:
        line2 = f"技术：综合技术分 {ts if ts is not None else '—'}"

    # 理论 / 结构
    if parts.get("structure_note"):
        line3 = f"结构：{parts['structure_note']}"
    else:
        tb = parts.get("theory_bias") or "中性"
        tn = parts.get("theory_note") or "四论共振有限"
        line3 = f"理论：{tb} — {tn}"

    return [line1, line2, line3]


def attach_explain(result: dict[str, Any], parts: dict[str, Any]) -> dict[str, Any]:
    out = dict(result)
    out["explain"] = explain_score(parts)
    return out
