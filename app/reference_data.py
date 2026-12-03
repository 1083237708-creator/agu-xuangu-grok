"""P0-3 ROUND7 参考数据（Grok 独立实现）。

全部走免费公开接口（优先 AKShare 东财）。失败不编造：返回 missing。
日构建调用；不要塞进高频盘中快照。
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

_TZ = ZoneInfo("Asia/Shanghai")


def _now() -> str:
    return datetime.now(_TZ).strftime("%Y-%m-%d %H:%M")


def _missing(kind: str, reason: str) -> dict[str, Any]:
    return {
        "kind": kind,
        "ok": False,
        "items": [],
        "source": None,
        "as_of": None,
        "missing_reason": reason,
        "generated_at": _now(),
    }


def _ok(kind: str, items: list, source: str, as_of: str | None = None) -> dict[str, Any]:
    return {
        "kind": kind,
        "ok": True,
        "items": items,
        "source": source,
        "as_of": as_of or date.today().isoformat(),
        "missing_reason": None,
        "generated_at": _now(),
    }


def fetch_restricted_release(symbol: str | None = None, days: int = 90) -> dict[str, Any]:
    """限售解禁。symbol 为 6 位码时尽量过滤个股；否则返回窗口内市场样本。"""
    kind = "restricted_release"
    try:
        import akshare as ak

        start = date.today()
        end = start + timedelta(days=days)
        df = ak.stock_restricted_release_detail_em(
            start_date=start.strftime("%Y%m%d"),
            end_date=end.strftime("%Y%m%d"),
        )
        if df is None or len(df) == 0:
            return _missing(kind, "接口返回空表")
        rows = df.to_dict(orient="records")
        if symbol:
            sym = symbol.zfill(6)
            rows = [r for r in rows if sym in str(r.values())]
        # 控制体积
        items = rows[:200]
        return _ok(kind, items, "AKShare stock_restricted_release_detail_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_profit_forecast(symbol: str | None = None) -> dict[str, Any]:
    """盈利预测（机构一致预期）。必须在展示层标注非公司承诺。"""
    kind = "profit_forecast"
    try:
        import akshare as ak

        df = ak.stock_profit_forecast_em()
        if df is None or len(df) == 0:
            return _missing(kind, "接口返回空表")
        rows = df.to_dict(orient="records")
        if symbol:
            sym = symbol.zfill(6)
            rows = [r for r in rows if sym in str(r.values())]
        items = rows[:50] if not symbol else rows[:20]
        out = _ok(kind, items, "AKShare stock_profit_forecast_em")
        out["disclaimer"] = "机构预测，非公司承诺"
        return out
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_repurchase(symbol: str | None = None) -> dict[str, Any]:
    kind = "repurchase"
    try:
        import akshare as ak

        df = ak.stock_repurchase_em()
        if df is None or len(df) == 0:
            return _missing(kind, "接口返回空表")
        rows = df.to_dict(orient="records")
        if symbol:
            sym = symbol.zfill(6)
            rows = [r for r in rows if sym in str(r.values())]
        return _ok(kind, rows[:100], "AKShare stock_repurchase_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_pledge_ratio(trade_date: str | None = None) -> dict[str, Any]:
    """股权质押比例（全市场表，按日）。trade_date=YYYYMMDD。"""
    kind = "pledge_ratio"
    try:
        import akshare as ak

        d = trade_date or (date.today() - timedelta(days=1)).strftime("%Y%m%d")
        df = ak.stock_gpzy_pledge_ratio_em(date=d)
        if df is None or len(df) == 0:
            return _missing(kind, f"接口返回空表 date={d}")
        items = df.to_dict(orient="records")[:300]
        return _ok(kind, items, "AKShare stock_gpzy_pledge_ratio_em", as_of=d)
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_concept_boards() -> dict[str, Any]:
    kind = "concept_boards"
    try:
        import akshare as ak

        df = ak.stock_board_concept_name_em()
        if df is None or len(df) == 0:
            return _missing(kind, "接口返回空表")
        items = df.to_dict(orient="records")
        return _ok(kind, items, "AKShare stock_board_concept_name_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_stock_reference(symbol: str) -> dict[str, Any]:
    """个股参考数据包：解禁 + 预测 + 回购（能取尽取，分项标缺失）。"""
    sym = symbol.zfill(6)
    return {
        "symbol": sym,
        "restricted_release": fetch_restricted_release(sym),
        "profit_forecast": fetch_profit_forecast(sym),
        "repurchase": fetch_repurchase(sym),
        "generated_at": _now(),
        "note": "分项独立；某项 missing 不影响其它项。展示预测时须带「机构预测，非公司承诺」。",
    }
