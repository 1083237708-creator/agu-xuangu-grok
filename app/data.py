"""行情与缓存（Grok 独立实现）。

主路径：AKShare 东财/新浪日线；失败返回 None，不编造。
本地 JSON 缓存默认 6 小时，路径 data/cache/。
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import pandas as pd

_CACHE_DIR = Path(__file__).resolve().parents[1] / "data" / "cache"
_DEFAULT_TTL = 6 * 3600


def _ensure_cache() -> None:
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)


def cache_get(key: str, ttl: int = _DEFAULT_TTL) -> Any | None:
    path = _CACHE_DIR / f"{key}.json"
    if not path.exists():
        return None
    try:
        if time.time() - path.stat().st_mtime > ttl:
            return None
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


def cache_set(key: str, obj: Any) -> None:
    _ensure_cache()
    path = _CACHE_DIR / f"{key}.json"
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


def normalize_symbol(code: str) -> str:
    """返回 6 位数字代码。"""
    c = code.strip().lower()
    for p in ("sh", "sz", "bj"):
        if c.startswith(p):
            c = c[2:]
    return c.zfill(6)


def market_prefix(code: str) -> str:
    s = normalize_symbol(code)
    if s.startswith(("5", "6", "9")):
        return "sh"
    if s.startswith(("4", "8")):
        return "bj"
    return "sz"


def fetch_hist(
    code: str,
    start: str = "20200101",
    end: str | None = None,
    adjust: str = "qfq",
) -> pd.DataFrame | None:
    """个股/指数尽量用东财日线；列统一为 date/open/high/low/close/volume/amount。"""
    sym = normalize_symbol(code)
    end = end or time.strftime("%Y%m%d")
    key = f"hist_{sym}_{start}_{end}_{adjust}"
    cached = cache_get(key)
    if cached:
        try:
            df = pd.DataFrame(cached)
            df["date"] = pd.to_datetime(df["date"])
            return df
        except Exception:  # noqa: BLE001
            pass
    try:
        import akshare as ak

        # 指数：000001 上证等
        if sym in {"000001", "399001", "399006", "000300", "000016", "000688", "000905", "000852"}:
            try:
                raw = ak.stock_zh_index_daily_em(symbol=f"{market_prefix(sym)}{sym}")
            except Exception:  # noqa: BLE001
                raw = ak.index_zh_a_hist(symbol=sym, period="daily", start_date=start, end_date=end)
            if raw is None or len(raw) == 0:
                return None
            cols = {c: str(c) for c in raw.columns}
            # 兼容中英文列名
            rename = {}
            for c in raw.columns:
                cl = str(c).lower()
                if "日期" in str(c) or cl == "date":
                    rename[c] = "date"
                elif "开" in str(c) or cl == "open":
                    rename[c] = "open"
                elif "高" in str(c) or cl == "high":
                    rename[c] = "high"
                elif "低" in str(c) or cl == "low":
                    rename[c] = "low"
                elif "收" in str(c) or cl == "close":
                    rename[c] = "close"
                elif "成交量" in str(c) or cl == "volume":
                    rename[c] = "volume"
                elif "成交额" in str(c) or "amount" in cl:
                    rename[c] = "amount"
            df = raw.rename(columns=rename)
        else:
            raw = ak.stock_zh_a_hist(
                symbol=sym,
                period="daily",
                start_date=start,
                end_date=end,
                adjust=adjust,
            )
            if raw is None or len(raw) == 0:
                return None
            rename = {}
            for c in raw.columns:
                if c in ("日期", "date"):
                    rename[c] = "date"
                elif c in ("开盘", "open"):
                    rename[c] = "open"
                elif c in ("最高", "high"):
                    rename[c] = "high"
                elif c in ("最低", "low"):
                    rename[c] = "low"
                elif c in ("收盘", "close"):
                    rename[c] = "close"
                elif c in ("成交量", "volume"):
                    rename[c] = "volume"
                elif c in ("成交额", "amount"):
                    rename[c] = "amount"
            df = raw.rename(columns=rename)

        need = ["date", "open", "high", "low", "close"]
        if not all(c in df.columns for c in need):
            return None
        out = pd.DataFrame(
            {
                "date": pd.to_datetime(df["date"]),
                "open": pd.to_numeric(df["open"], errors="coerce"),
                "high": pd.to_numeric(df["high"], errors="coerce"),
                "low": pd.to_numeric(df["low"], errors="coerce"),
                "close": pd.to_numeric(df["close"], errors="coerce"),
                "volume": pd.to_numeric(df["volume"], errors="coerce") if "volume" in df.columns else 0,
                "amount": pd.to_numeric(df["amount"], errors="coerce") if "amount" in df.columns else 0,
            }
        ).dropna(subset=["close"]).sort_values("date").reset_index(drop=True)
        if len(out) < 30:
            return None
        payload = out.copy()
        payload["date"] = payload["date"].dt.strftime("%Y-%m-%d")
        cache_set(key, payload.to_dict(orient="records"))
        return out
    except Exception:  # noqa: BLE001
        return None


def fetch_spot_map() -> dict[str, dict] | None:
    """全市场快照 code -> 行（尽量精简字段）。"""
    key = "spot_em"
    cached = cache_get(key, ttl=300)
    if cached:
        return cached
    try:
        import akshare as ak

        df = ak.stock_zh_a_spot_em()
        if df is None or len(df) == 0:
            return None
        code_col = "代码" if "代码" in df.columns else "code"
        name_col = "名称" if "名称" in df.columns else "name"
        out: dict[str, dict] = {}
        for _, r in df.iterrows():
            code = str(r[code_col]).zfill(6)
            out[code] = {
                "code": code,
                "name": str(r.get(name_col, "")),
                "price": _num(r.get("最新价")),
                "pct": _num(r.get("涨跌幅")),
                "amount": _num(r.get("成交额")),
                "volume_ratio": _num(r.get("量比")),
                "turnover": _num(r.get("换手率")),
            }
        cache_set(key, out)
        return out
    except Exception:  # noqa: BLE001
        return None


def _num(x: Any) -> float | None:
    try:
        if x is None or (isinstance(x, float) and pd.isna(x)):
            return None
        return float(x)
    except (TypeError, ValueError):
        return None
