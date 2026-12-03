"""核心技术指标与多空状态（Grok 独立、轻量实现）。"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def _sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n).mean()


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """在 OHLCV 上增加常用列；输入需含 close/high/low/volume。"""
    out = df.copy()
    c = out["close"].astype(float)
    h = out["high"].astype(float)
    l = out["low"].astype(float)
    v = out["volume"].astype(float) if "volume" in out.columns else pd.Series(0, index=out.index)

    out["ma5"] = _sma(c, 5)
    out["ma10"] = _sma(c, 10)
    out["ma20"] = _sma(c, 20)
    out["ma60"] = _sma(c, 60)
    out["ma120"] = _sma(c, 120)

    # MACD
    exp12, exp26 = _ema(c, 12), _ema(c, 26)
    out["dif"] = exp12 - exp26
    out["dea"] = _ema(out["dif"], 9)
    out["macd_hist"] = (out["dif"] - out["dea"]) * 2

    # RSI 14
    delta = c.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    out["rsi14"] = 100 - (100 / (1 + rs))

    # ATR 14
    prev_c = c.shift(1)
    tr = pd.concat([(h - l), (h - prev_c).abs(), (l - prev_c).abs()], axis=1).max(axis=1)
    out["atr14"] = tr.rolling(14).mean()

    # 布林
    mid = _sma(c, 20)
    std = c.rolling(20).std()
    out["boll_mid"] = mid
    out["boll_up"] = mid + 2 * std
    out["boll_dn"] = mid - 2 * std
    out["boll_pct"] = (c - out["boll_dn"]) / (out["boll_up"] - out["boll_dn"]).replace(0, np.nan)

    # 量比近似：当日量 / 5 日均量
    out["vol_ma5"] = _sma(v, 5)
    out["volume_ratio_approx"] = v / out["vol_ma5"].replace(0, np.nan)

    # 动量
    out["ret_5"] = c.pct_change(5) * 100
    out["ret_20"] = c.pct_change(20) * 100
    out["ret_60"] = c.pct_change(60) * 100

    return out


def latest_states(df: pd.DataFrame) -> dict:
    """最后一根 K 的多空解读 + 驱动短语。"""
    if df is None or len(df) < 60:
        return {"ok": False, "reason": "K线不足60根"}
    d = add_indicators(df)
    row = d.iloc[-1]
    prev = d.iloc[-2]

    bull, bear = 0, 0
    drivers: list[str] = []

    # 均线
    if row["close"] > row["ma20"]:
        bull += 1
        drivers.append("站上MA20")
    else:
        bear += 1
        drivers.append("跌破MA20")
    if row["ma5"] > row["ma20"]:
        bull += 1
    else:
        bear += 1
    ma60_side = "above" if row["close"] > row["ma60"] else "below"

    # MACD
    if row["dif"] > row["dea"]:
        bull += 1
        if prev["dif"] <= prev["dea"]:
            drivers.append("MACD金叉")
    else:
        bear += 1
        if prev["dif"] >= prev["dea"]:
            drivers.append("MACD死叉")

    # RSI
    rsi = float(row["rsi14"]) if pd.notna(row["rsi14"]) else 50.0
    if rsi < 30:
        bull += 1
        drivers.append("RSI超卖区")
    elif rsi > 70:
        bear += 1
        drivers.append("RSI超买区")
    elif rsi > float(prev["rsi14"]) if pd.notna(prev["rsi14"]) else 50:
        drivers.append("RSI回升")

    # 布林位置
    bp = float(row["boll_pct"]) if pd.notna(row["boll_pct"]) else 0.5
    if bp < 0.2:
        drivers.append("接近布林下轨")
        bull += 1
    elif bp > 0.85:
        drivers.append("接近布林上轨")
        bear += 1

    tech_score = int(round(50 + (bull - bear) * 6))
    tech_score = max(0, min(100, tech_score))

    return {
        "ok": True,
        "date": str(row["date"])[:10] if "date" in row.index else None,
        "close": round(float(row["close"]), 3),
        "ret_5d": round(float(row["ret_5"]), 2) if pd.notna(row["ret_5"]) else None,
        "ret_20d": round(float(row["ret_20"]), 2) if pd.notna(row["ret_20"]) else None,
        "ret_60d": round(float(row["ret_60"]), 2) if pd.notna(row["ret_60"]) else None,
        "rsi14": round(rsi, 2),
        "ma60_side": ma60_side,
        "volume_ratio": round(float(row["volume_ratio_approx"]), 2)
        if pd.notna(row["volume_ratio_approx"])
        else None,
        "bull_cnt": bull,
        "bear_cnt": bear,
        "tech_score": tech_score,
        "tech_drivers": drivers[:5],
        "squeeze": "long" if row["dif"] > row["dea"] and row["close"] > row["ma20"] else (
            "short" if row["dif"] < row["dea"] and row["close"] < row["ma20"] else "neutral"
        ),
    }
