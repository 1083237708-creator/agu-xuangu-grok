"""个股/指数综合分析入口（Grok 线）。"""
from __future__ import annotations

from typing import Any

from . import data as data_mod
from . import indicators
from .index_advice import advise
from .scoring_explain import explain_score


def analyze(code: str) -> dict[str, Any]:
    sym = data_mod.normalize_symbol(code)
    df = data_mod.fetch_hist(sym)
    if df is None:
        return {
            "ok": False,
            "code": sym,
            "missing_reason": "无法获取日线（网络或代码无效）",
        }

    st = indicators.latest_states(df)
    if not st.get("ok"):
        return {"ok": False, "code": sym, "missing_reason": st.get("reason")}

    # 形态极简：均线排列
    d = indicators.add_indicators(df)
    last = d.iloc[-1]
    pattern_hits: list[str] = []
    if last["ma5"] > last["ma10"] > last["ma20"]:
        pattern_hits.append("短期均线多头排列")
        pattern_bias = "long"
    elif last["ma5"] < last["ma10"] < last["ma20"]:
        pattern_hits.append("短期均线空头排列")
        pattern_bias = "short"
    else:
        pattern_bias = "neutral"

    pattern_score = 60 if pattern_bias == "long" else (40 if pattern_bias == "short" else 50)
    tech_score = int(st["tech_score"])
    # 理论占位：用 MA60 与动量近似
    theory_bias = "偏多" if st["ma60_side"] == "above" and (st.get("ret_20d") or 0) > 0 else (
        "偏空" if st["ma60_side"] == "below" and (st.get("ret_20d") or 0) < 0 else "中性"
    )
    theory_score = 58 if theory_bias == "偏多" else (42 if theory_bias == "偏空" else 50)
    theory_note = f"MA60 {st['ma60_side']}，20日涨跌 {st.get('ret_20d')}%"

    total = int(round(0.30 * pattern_score + 0.40 * tech_score + 0.30 * theory_score))
    if (st.get("ret_5d") or 0) <= -12:
        total = min(total, 52)

    bias = "偏多" if total >= 58 else ("偏空" if total <= 42 else "中性")

    explain = explain_score(
        {
            "pattern_hits": pattern_hits,
            "pattern_bias": pattern_bias,
            "tech_score": tech_score,
            "tech_drivers": st.get("tech_drivers") or [],
            "theory_bias": theory_bias,
            "theory_note": theory_note,
        }
    )

    advice = advise(
        {
            "code": sym,
            "ret_5d": st.get("ret_5d"),
            "ret_60d": st.get("ret_60d"),
            "volume_ratio": st.get("volume_ratio"),
            "ma60_side": st.get("ma60_side"),
            "squeeze": st.get("squeeze"),
            "vol_score": tech_score,
            "bull_cnt": st.get("bull_cnt"),
            "bear_cnt": st.get("bear_cnt"),
        }
    )

    spot = data_mod.fetch_spot_map() or {}
    name = (spot.get(sym) or {}).get("name") or ""

    return {
        "ok": True,
        "code": sym,
        "name": name,
        "close": st["close"],
        "date": st.get("date"),
        "score": total,
        "bias": bias,
        "pattern_score": pattern_score,
        "tech_score": tech_score,
        "theory_score": theory_score,
        "explain": explain,
        "advice": advice.get("text"),
        "advice_level": advice.get("level_id"),
        "states": st,
        "disclaimer": "研究用规则输出，非投资建议",
    }
