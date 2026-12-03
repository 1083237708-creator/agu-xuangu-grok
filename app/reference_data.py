"""P0-3 ROUND7 参考数据（Grok 独立实现，扩展版）。

全部走免费公开接口（优先 AKShare）。失败不编造：返回 missing。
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


def _ok(kind: str, items: list, source: str, as_of: str | None = None, **extra: Any) -> dict[str, Any]:
    out = {
        "kind": kind,
        "ok": True,
        "items": items,
        "source": source,
        "as_of": as_of or date.today().isoformat(),
        "missing_reason": None,
        "generated_at": _now(),
    }
    out.update(extra)
    return out


def _records(df, limit: int = 200) -> list:
    if df is None or len(df) == 0:
        return []
    return df.head(limit).to_dict(orient="records")


def _filter_symbol(rows: list, symbol: str | None) -> list:
    if not symbol:
        return rows
    sym = symbol.zfill(6)
    return [r for r in rows if sym in str(r.values())]


def fetch_restricted_release(symbol: str | None = None, days: int = 90) -> dict[str, Any]:
    kind = "restricted_release"
    try:
        import akshare as ak

        start = date.today()
        end = start + timedelta(days=days)
        df = ak.stock_restricted_release_detail_em(
            start_date=start.strftime("%Y%m%d"),
            end_date=end.strftime("%Y%m%d"),
        )
        rows = _filter_symbol(_records(df, 300), symbol)
        if not rows and df is not None and len(df) == 0:
            return _missing(kind, "接口返回空表")
        return _ok(kind, rows, "AKShare stock_restricted_release_detail_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_restricted_queue(symbol: str) -> dict[str, Any]:
    kind = "restricted_queue"
    try:
        import akshare as ak

        df = ak.stock_restricted_release_queue_em(symbol=symbol.zfill(6))
        rows = _records(df, 50)
        if not rows:
            return _missing(kind, "接口返回空表")
        return _ok(kind, rows, "AKShare stock_restricted_release_queue_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_profit_forecast(symbol: str | None = None) -> dict[str, Any]:
    kind = "profit_forecast"
    try:
        import akshare as ak

        df = ak.stock_profit_forecast_em()
        rows = _filter_symbol(_records(df, 80), symbol)
        if not rows and (df is None or len(df) == 0):
            return _missing(kind, "接口返回空表")
        return _ok(
            kind,
            rows[:50] if not symbol else rows[:20],
            "AKShare stock_profit_forecast_em",
            disclaimer="机构预测，非公司承诺",
        )
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_repurchase(symbol: str | None = None) -> dict[str, Any]:
    kind = "repurchase"
    try:
        import akshare as ak

        df = ak.stock_repurchase_em()
        rows = _filter_symbol(_records(df, 150), symbol)
        if not rows and (df is None or len(df) == 0):
            return _missing(kind, "接口返回空表")
        return _ok(kind, rows[:100], "AKShare stock_repurchase_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_pledge_ratio(trade_date: str | None = None) -> dict[str, Any]:
    kind = "pledge_ratio"
    try:
        import akshare as ak

        d = trade_date or (date.today() - timedelta(days=1)).strftime("%Y%m%d")
        df = ak.stock_gpzy_pledge_ratio_em(date=d)
        rows = _records(df, 300)
        if not rows:
            return _missing(kind, f"接口返回空表 date={d}")
        return _ok(kind, rows, "AKShare stock_gpzy_pledge_ratio_em", as_of=d)
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_hold_change(symbol: str | None = None) -> dict[str, Any]:
    """高管/股东增减持明细（东财）。"""
    kind = "hold_change"
    try:
        import akshare as ak

        df = ak.stock_hold_management_detail_em()
        rows = _filter_symbol(_records(df, 300), symbol)
        if not rows and (df is None or len(df) == 0):
            return _missing(kind, "接口返回空表")
        return _ok(kind, rows[:100], "AKShare stock_hold_management_detail_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_margin_sse(start: str | None = None, end: str | None = None) -> dict[str, Any]:
    """上交所两融汇总。"""
    kind = "margin_sse"
    try:
        import akshare as ak

        end = end or date.today().strftime("%Y%m%d")
        start = start or (date.today() - timedelta(days=40)).strftime("%Y%m%d")
        df = ak.stock_margin_sse(start_date=start, end_date=end)
        rows = _records(df, 60)
        if not rows:
            return _missing(kind, "接口返回空表")
        return _ok(kind, rows, "AKShare stock_margin_sse", as_of=end)
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_institute_survey(symbol: str | None = None) -> dict[str, Any]:
    """机构调研统计（东财 jgdy）。"""
    kind = "institute_survey"
    try:
        import akshare as ak

        # 统计表更稳；个股明细视版本提供 stock_jgdy_detail_em
        if symbol and hasattr(ak, "stock_jgdy_detail_em"):
            df = ak.stock_jgdy_detail_em(symbol=symbol.zfill(6))
        elif hasattr(ak, "stock_jgdy_tj_em"):
            df = ak.stock_jgdy_tj_em()
        else:
            return _missing(kind, "当前 akshare 无 jgdy 接口")
        rows = _filter_symbol(_records(df, 100), symbol)
        if not rows and (df is None or len(df) == 0):
            return _missing(kind, "接口返回空表")
        return _ok(kind, rows[:80], "AKShare stock_jgdy_*_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_concept_boards() -> dict[str, Any]:
    kind = "concept_boards"
    try:
        import akshare as ak

        df = ak.stock_board_concept_name_em()
        rows = _records(df, 400)
        if not rows:
            return _missing(kind, "接口返回空表")
        return _ok(kind, rows, "AKShare stock_board_concept_name_em")
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_concept_cons(name: str) -> dict[str, Any]:
    kind = "concept_cons"
    try:
        import akshare as ak

        df = ak.stock_board_concept_cons_em(symbol=name)
        rows = _records(df, 200)
        if not rows:
            return _missing(kind, f"成分空: {name}")
        return _ok(kind, rows, "AKShare stock_board_concept_cons_em", concept=name)
    except Exception as e:  # noqa: BLE001
        return _missing(kind, f"{type(e).__name__}: {str(e)[:120]}")


def fetch_stock_reference(symbol: str) -> dict[str, Any]:
    sym = symbol.zfill(6)
    return {
        "symbol": sym,
        "restricted_release": fetch_restricted_release(sym),
        "restricted_queue": fetch_restricted_queue(sym),
        "profit_forecast": fetch_profit_forecast(sym),
        "repurchase": fetch_repurchase(sym),
        "hold_change": fetch_hold_change(sym),
        "institute_survey": fetch_institute_survey(sym),
        "generated_at": _now(),
        "note": "分项独立；某项 missing 不影响其它项。预测须标注「机构预测，非公司承诺」。",
    }


def fetch_market_reference() -> dict[str, Any]:
    return {
        "margin_sse": fetch_margin_sse(),
        "pledge_ratio": fetch_pledge_ratio(),
        "restricted_release_window": fetch_restricted_release(days=30),
        "concept_boards": fetch_concept_boards(),
        "generated_at": _now(),
    }
