"""P0-1 板块回测面板诚实化（Grok 独立实现）。

不依赖 Muse 线 sector_signals 源码。输入为统一口径的 system 统计字典，
输出「允许展示的字段」与文案，避免在有效性不足时突出夏普/盈亏比/深回撤。
"""
from __future__ import annotations

from typing import Any


def evaluate_system_display(system: dict[str, Any]) -> dict[str, Any]:
    """根据回测汇总决定前端该怎么展示。

    期望 system 至少可含：
      trades, win_rate, avg_ret, max_drawdown_pct, sharpe,
      profit_factor, pl_ratio, verdict, warn, note
    """
    trades = int(system.get("trades") or 0)
    win_rate = system.get("win_rate")
    avg_ret = system.get("avg_ret")
    max_dd = system.get("max_drawdown_pct")
    verdict = (system.get("verdict") or "").strip()

    fail = False
    reasons: list[str] = []

    if trades < 30:
        fail = True
        reasons.append("样本不足（<30 笔）")
    if win_rate is not None and win_rate < 45:
        fail = True
        reasons.append(f"胜率 {win_rate}% < 45%")
    if avg_ret is not None and avg_ret <= 0:
        fail = True
        reasons.append(f"平均收益 {avg_ret}% ≤ 0")
    if max_dd is not None and max_dd < -40:
        fail = True
        reasons.append(f"汇总最大回撤 {max_dd}% < -40%")
    if "有效性不足" in verdict or "样本不足" in verdict:
        fail = True
        if verdict not in reasons:
            reasons.append(verdict)

    if fail:
        return {
            "pass": False,
            "title": "回测未通过有效性门槛",
            "headline": "；".join(reasons) if reasons else "有效性不足，仅供参考",
            "show_metrics": {
                "trades": trades,
                "win_rate": win_rate,
            },
            "hide_metrics": ["sharpe", "pl_ratio", "profit_factor", "max_drawdown_pct", "total_ret_pct"],
            "collapsed_default": True,
            "note": system.get("note")
            or "全行业选定指标对的已平仓交易汇总仅作研究；未通过门槛时不展示夏普/盈亏比/深回撤大数字。",
        }

    return {
        "pass": True,
        "title": verdict or "有效性尚可，仍须结合评分与盘面",
        "headline": f"样本 {trades} 笔 · 胜率 {win_rate}% · 均收益 {avg_ret}%",
        "show_metrics": {
            "trades": trades,
            "win_rate": win_rate,
            "avg_ret": avg_ret,
            "avg_hold_days": system.get("avg_hold_days"),
            "max_drawdown_pct": max_dd,
            "sharpe": system.get("sharpe"),
            "pl_ratio": system.get("pl_ratio"),
            "profit_factor": system.get("profit_factor"),
        },
        "hide_metrics": [],
        "collapsed_default": True,  # 全站汇总默认仍折叠，突出分行业状态
        "note": system.get("note") or "",
    }


def industry_stats_display(pair_stats: dict[str, Any] | None, min_trades: int = 10) -> dict[str, Any]:
    """单行业 pair_stats：样本不足时不展示胜率/均值。"""
    if not pair_stats:
        return {"ok": False, "label": "无统计", "trades": 0}
    n = int(pair_stats.get("trades") or 0)
    if n < min_trades:
        return {"ok": False, "label": "样本不足", "trades": n}
    return {
        "ok": True,
        "label": "可参考",
        "trades": n,
        "win_rate": pair_stats.get("win_rate"),
        "avg_ret": pair_stats.get("avg_ret"),
        "total_ret": pair_stats.get("total_ret"),
    }


def demo_failed_system() -> dict[str, Any]:
    """与线上曾出现的「有效性不足 + 深回撤」同结构的演示输入。"""
    return {
        "trades": 1648,
        "win_rate": 41.7,
        "avg_ret": 1.06,
        "avg_hold_days": 8.5,
        "max_drawdown_pct": -93.4,
        "sharpe": 1.08,
        "pl_ratio": 2.78,
        "profit_factor": 1.98,
        "verdict": "有效性不足，仅供参考",
        "warn": True,
        "note": "统计口径：全部行业各自选定指标对的历史已平仓交易汇总。",
    }
