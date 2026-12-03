"""市场情绪粗算（涨跌家数 / 涨停近似，免费源）。"""
from __future__ import annotations

from typing import Any

from . import data as data_mod


def build_sentiment() -> dict[str, Any]:
    spot = data_mod.fetch_spot_map()
    if not spot:
        return {
            "ok": False,
            "missing_reason": "全市场快照不可用",
            "source": None,
        }

    up = down = flat = 0
    limit_up = 0
    amounts = []
    for r in spot.values():
        pct = r.get("pct")
        if pct is None:
            continue
        if pct > 0.01:
            up += 1
        elif pct < -0.01:
            down += 1
        else:
            flat += 1
        # 主板约 10%，创业/科创 20% — 粗判
        code = r.get("code") or ""
        thr = 9.5
        if code.startswith(("300", "688", "8", "4")):
            thr = 19.0
        if pct >= thr:
            limit_up += 1
        if r.get("amount"):
            amounts.append(r["amount"])

    total = up + down + flat
    up_ratio = round(up / total * 100, 1) if total else None

    # 简单情绪分：上涨占比映射到 0–100，涨停加分
    score = 50.0
    if up_ratio is not None:
        score = up_ratio
    score = min(100.0, score + min(15.0, limit_up / 10.0))

    if score >= 70:
        mood = "偏强"
    elif score >= 55:
        mood = "中性偏多"
    elif score >= 45:
        mood = "分歧"
    elif score >= 30:
        mood = "偏弱"
    else:
        mood = "冷清"

    return {
        "ok": True,
        "mood": mood,
        "score": round(score, 1),
        "up": up,
        "down": down,
        "flat": flat,
        "up_ratio": up_ratio,
        "limit_up_count": limit_up,
        "source": "AKShare stock_zh_a_spot_em",
        "note": "涨停为涨跌幅阈值粗判，非官方涨停池；炸板/晋级需东财涨停池字段另接",
    }
