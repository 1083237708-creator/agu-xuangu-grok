"""P0-2 指数操作建议分档（Grok 独立实现）。

输入为已算好的诊断字段（不必依赖 Muse 的 index_diag 模块），
输出可区分的档位文案 + 一条主导理由。
"""
from __future__ import annotations

from typing import Any


# 档位：id, 文案
_LEVELS = (
    ("deep_rebound", "深跌反抽观察"),
    ("weak_range", "弱势震荡观望"),
    ("range_strong", "震荡偏强定投"),
    ("trend_repair", "趋势修复试仓"),
    ("overheat", "过热谨慎"),
)


def _f(x: Any, default: float = 0.0) -> float:
    try:
        if x is None:
            return default
        return float(x)
    except (TypeError, ValueError):
        return default


def advise(diag: dict[str, Any]) -> dict[str, Any]:
    """根据诊断字典生成分档建议。

    常用字段（有则用，无则中性）：
      ret_5d, ret_20d, ret_60d  百分比，如 -7.84
      volume_ratio              量比
      ma60_side                 'above' | 'below' | 'entangled'
      squeeze                   'long' | 'short' | 'neutral'
      vol_score                 量分 0–100
      bull_cnt, bear_cnt        指标多空计数
      name, code, close, pct    展示用
    """
    ret_5 = _f(diag.get("ret_5d"))
    ret_60 = _f(diag.get("ret_60d"))
    vr = _f(diag.get("volume_ratio"), 1.0)
    side = (diag.get("ma60_side") or "entangled").lower()
    sq = (diag.get("squeeze") or "neutral").lower()
    vol_score = _f(diag.get("vol_score"), 50.0)
    bull = int(diag.get("bull_cnt") or 0)
    bear = int(diag.get("bear_cnt") or 0)

    # --- 打分选档（可解释规则，非黑箱）---
    if ret_5 >= 12 or (ret_5 >= 8 and vol_score < 40):
        level_id = "overheat"
        reason = f"近5日涨幅 {ret_5:.1f}%" + (" 且量分偏低" if vol_score < 40 else "，短期过热风险")
    elif ret_60 <= -15 and ret_5 >= 3 and side != "above":
        level_id = "deep_rebound"
        reason = f"60日 {ret_60:.1f}% 后近5日反弹 {ret_5:.1f}%，仍在均线压力区观察"
    elif side == "above" and sq in ("long", "neutral") and ret_60 > -5:
        if bull >= bear + 5 and vol_score >= 50:
            level_id = "trend_repair"
            reason = f"站上 MA60，指标多头 {bull}/空头 {bear}，量分 {vol_score:.0f}"
        else:
            level_id = "range_strong"
            reason = f"MA60 上方，Squeeze={sq}，适合定投式参与而非追高"
    elif side == "below" and sq == "short":
        level_id = "weak_range"
        reason = f"MA60 下方且 Squeeze 偏空，量比 {vr:.2f}"
    elif side == "above":
        level_id = "range_strong"
        reason = f"价格在 MA60 上方，量比 {vr:.2f}"
    else:
        level_id = "weak_range"
        reason = f"均线纠缠或偏弱，60日 {ret_60:.1f}%"

    label = dict(_LEVELS)[level_id]
    return {
        "code": diag.get("code"),
        "name": diag.get("name"),
        "level_id": level_id,
        "advice": label,
        "reason": reason,
        "text": f"{label}（{reason}）",
        "disclaimer": "规则模板生成，仅供研究，非投资建议",
    }


def advise_batch(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [advise(x) for x in items]
