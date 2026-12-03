"""P1-3 分层选股候选池（Grok 独立实现）。

输入为代码列表 + 可选标签，输出去重后的分层池说明。
真正的行情筛选由调用方用快照完成；本模块管「池构成规则」。
"""
from __future__ import annotations

from typing import Iterable


def build_layered_pool(
    *,
    liquidity: Iterable[str] | None = None,
    sentiment: Iterable[str] | None = None,
    structure: Iterable[str] | None = None,
    cap_liquidity: int = 60,
    cap_sentiment: int = 40,
    cap_structure: int = 40,
    cap_total: int = 120,
) -> dict:
    a = list(dict.fromkeys(liquidity or []))[:cap_liquidity]
    b = list(dict.fromkeys(sentiment or []))[:cap_sentiment]
    c = list(dict.fromkeys(structure or []))[:cap_structure]

    ordered: list[str] = []
    seen: set[str] = set()
    for code in a + b + c:
        if code in seen:
            continue
        seen.add(code)
        ordered.append(code)
        if len(ordered) >= cap_total:
            break

    return {
        "pool_a_liquidity": a,
        "pool_b_sentiment": b,
        "pool_c_structure": c,
        "codes": ordered,
        "size": len(ordered),
        "composition_note": (
            f"分层池：流动性≤{cap_liquidity} + 情绪≤{cap_sentiment} "
            f"+ 结构≤{cap_structure}，去重后 cap {cap_total}；非全 A 扫描。"
        ),
    }
