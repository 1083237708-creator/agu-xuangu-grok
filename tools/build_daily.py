#!/usr/bin/env python3
"""日更：情绪 + 指数建议 + 市场参考数据 → out/daily.json"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.analyze import analyze  # noqa: E402
from app.daily_summary import build_summary  # noqa: E402
from app.market_sentiment import build_sentiment  # noqa: E402
from app.reference_data import fetch_market_reference  # noqa: E402
from app.sector_panel import demo_failed_system, evaluate_system_display  # noqa: E402

_TZ = ZoneInfo("Asia/Shanghai")
OUT = ROOT / "out"

INDEX_CODES = [
    ("000001", "上证指数"),
    ("399001", "深证成指"),
    ("000300", "沪深300"),
    ("399006", "创业板指"),
    ("000016", "上证50"),
    ("000688", "科创50"),
]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sent = build_sentiment()
    indices = []
    index_lines = []
    for code, name in INDEX_CODES:
        r = analyze(code)
        r["name"] = r.get("name") or name
        indices.append(r)
        if r.get("ok") and r.get("advice"):
            index_lines.append(f"{name} → {r['advice']}")

    summary = build_summary(
        sentiment={
            "mood": sent.get("mood"),
            "score": sent.get("score"),
            "limit_up_count": sent.get("limit_up_count"),
        },
        index_lines=index_lines[:4],
        as_of=datetime.now(_TZ).strftime("%Y-%m-%d %H:%M"),
    )

    # 参考数据较重，允许部分失败
    try:
        market_ref = fetch_market_reference()
    except Exception as e:  # noqa: BLE001
        market_ref = {"ok": False, "missing_reason": str(e)[:160]}

    payload = {
        "generated_at": datetime.now(_TZ).isoformat(),
        "sentiment": sent,
        "summary": summary,
        "indices": indices,
        "market_reference": market_ref,
        "sector_panel_demo": evaluate_system_display(demo_failed_system()),
        "disclaimer": "Grok 线日更研究输出，非投资建议",
    }
    path = OUT / "daily.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
