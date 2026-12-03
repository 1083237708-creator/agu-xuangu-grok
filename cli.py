#!/usr/bin/env python3
"""agu-xuangu-grok 命令行入口。"""
from __future__ import annotations

import json
import sys


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in {"-h", "--help", "help"}:
        print(
            "用法:\n"
            "  python cli.py analyze <code>     # 综合分析 000001 / 600000\n"
            "  python cli.py sentiment          # 市场情绪\n"
            "  python cli.py summary            # 今日摘要演示/组装\n"
            "  python cli.py panel-demo         # 回测面板诚实化演示\n"
            "  python cli.py advice-demo        # 指数分档演示\n"
            "  python cli.py ref <code>         # 个股 ROUND7 参考数据\n"
            "  python cli.py market-ref         # 市场层参考（两融/质押/解禁窗）\n"
            "  python cli.py explain-demo\n"
            "  python cli.py build              # 写出 out/daily.json\n"
        )
        return 0

    cmd = argv[0]

    if cmd == "analyze":
        if len(argv) < 2:
            print("需要代码，例如: python cli.py analyze 600000", file=sys.stderr)
            return 2
        from app.analyze import analyze

        _print(analyze(argv[1]))
        return 0

    if cmd == "sentiment":
        from app.market_sentiment import build_sentiment

        _print(build_sentiment())
        return 0

    if cmd == "panel-demo":
        from app.sector_panel import demo_failed_system, evaluate_system_display

        raw = demo_failed_system()
        _print({"input_system": raw, "display": evaluate_system_display(raw)})
        return 0

    if cmd == "advice-demo":
        from app.index_advice import advise_batch

        samples = [
            {
                "code": "sh000001",
                "name": "上证指数",
                "ret_5d": 5.5,
                "ret_60d": -7.84,
                "volume_ratio": 0.87,
                "ma60_side": "below",
                "squeeze": "short",
                "vol_score": 46,
                "bull_cnt": 34,
                "bear_cnt": 6,
            },
            {
                "code": "sh000016",
                "name": "上证50",
                "ret_5d": 3.17,
                "ret_60d": -3.5,
                "volume_ratio": 0.75,
                "ma60_side": "above",
                "squeeze": "long",
                "vol_score": 41,
                "bull_cnt": 34,
                "bear_cnt": 8,
            },
            {
                "code": "sh000688",
                "name": "科创50",
                "ret_5d": 17.84,
                "ret_60d": -15.16,
                "volume_ratio": 0.85,
                "ma60_side": "above",
                "squeeze": "long",
                "vol_score": 44,
                "bull_cnt": 36,
                "bear_cnt": 6,
            },
        ]
        _print(advise_batch(samples))
        return 0

    if cmd == "summary":
        from app.daily_summary import demo_summary

        _print(demo_summary())
        return 0

    if cmd == "ref":
        if len(argv) < 2:
            print("需要股票代码，例如: python cli.py ref 600000", file=sys.stderr)
            return 2
        from app.reference_data import fetch_stock_reference

        _print(fetch_stock_reference(argv[1]))
        return 0

    if cmd == "market-ref":
        from app.reference_data import fetch_market_reference

        _print(fetch_market_reference())
        return 0

    if cmd == "explain-demo":
        from app.scoring_explain import explain_score

        _print(
            explain_score(
                {
                    "pattern_hits": ["均线多头排列"],
                    "pattern_bias": "long",
                    "tech_score": 62,
                    "tech_drivers": ["RSI 从超卖区回升", "量比改善"],
                    "theory_bias": "偏多",
                    "theory_note": "价格在中枢上沿附近",
                }
            )
        )
        return 0

    if cmd == "build":
        from tools.build_daily import main as build_main

        return build_main()

    print(f"未知命令: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
