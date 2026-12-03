# agu-xuangu-grok

**Grok 独立实现线** — 与 [agu-xuangu](https://github.com/1083237708-creator/agu-xuangu)（Muse 线）**并行**，不在其分支上改代码。

- Muse 线站点：https://1083237708-creator.github.io/agu-xuangu/
- 原则：免费公开源 · 缺失标缺失 · 手机可读 · 非投资建议

## 功能一览

| 模块 | 说明 | 路径 |
|------|------|------|
| 日线 + 缓存 | AKShare 东财/指数日线，6h JSON 缓存 | `app/data.py` |
| 指标与状态 | MA/MACD/RSI/布林/动量 + 多空驱动语 | `app/indicators.py` |
| 综合分析 | 评分 + explain 三句 + 分档建议 | `app/analyze.py` |
| 市场情绪 | 涨跌家数/粗涨停/情绪分 | `app/market_sentiment.py` |
| 回测面板规则 | 有效性不足时隐藏误导指标 | `app/sector_panel.py` |
| 指数建议分档 | 5 档 + 主导理由 | `app/index_advice.py` |
| ROUND7 参考 | 解禁/预测/回购/质押/增减持/两融/调研/概念 | `app/reference_data.py` |
| 今日摘要 | 一页纸组装 | `app/daily_summary.py` |
| 分层选股池 | 流动性/情绪/结构 | `app/screen_pool.py` |
| 日更脚本 | 写出 `out/daily.json` | `tools/build_daily.py` |
| Actions | 工作日定时构建 artifact | `.github/workflows/daily.yml` |

## 快速开始

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python cli.py analyze 600000
python cli.py analyze 000001
python cli.py sentiment
python cli.py ref 600000
python cli.py market-ref
python cli.py panel-demo
python cli.py build          # → out/daily.json
```

手机上可看 Actions 产物里的 `daily.json`，或本地跑 CLI。

## 与 Muse 线

见 [docs/与Muse线关系.md](docs/与Muse线关系.md)。本仓库不自动覆盖 Muse 线；合并请你人工挑选。

## 免责声明

仅供学习与研究，**不构成投资建议**。
