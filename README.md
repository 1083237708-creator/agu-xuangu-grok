# agu-xuangu-grok

**Grok 独立实现线** — 与 [agu-xuangu](https://github.com/1083237708-creator/agu-xuangu)（Muse 线）**并行**，不在其分支上改代码。

- 线上对照（Muse 线站点）：https://1083237708-creator.github.io/agu-xuangu/
- 任务书来源：审站结论 + ROUND7 规格；本仓库按同一产品目标**重写模块**，不复制粘贴 Muse 业务代码。
- 原则：免费公开源 · 缺失标缺失 · 手机可读 · 非投资建议

## 本仓库做什么

| 模块 | 对应优化 | 路径 |
|------|----------|------|
| 回测面板诚实化 | P0-1 | `app/sector_panel.py` |
| 指数建议分档 | P0-2 | `app/index_advice.py` |
| ROUND7 参考数据 | P0-3 | `app/reference_data.py` |
| 今日一页纸摘要 | P1-1 | `app/daily_summary.py` |
| 评分三句解释 | P1-2 | `app/scoring_explain.py` |
| 分层选股池 | P1-3 | `app/screen_pool.py` |
| CLI 演示入口 | — | `cli.py` |

日线/全站 HTML 构建可后续接 GitHub Actions；当前以**可运行模块 + JSON 输出**为主，便于手机上查日志与对接。

## 快速开始

```bash
python3 -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python cli.py advice sh000001          # 指数分档建议
python cli.py summary                  # 今日摘要（需网络拉情绪/板块时可扩展）
python cli.py ref 600000               # 个股参考数据（解禁/预测等，失败标缺失）
python cli.py panel-demo               # 回测面板展示规则演示
```

## 与 Muse 线的关系

| | Muse 线 `agu-xuangu` | 本仓库 `agu-xuangu-grok` |
|--|---------------------|-------------------------|
| 维护者 | Muse / 原流水线 | Grok 独立提交 |
| 代码基础 | 既有大站引擎 | 按任务书重写关键能力 |
| 合并 | — | 需要时由你人工挑选合并，**不自动覆盖** Muse 线 |

## 免责声明

仅供学习与研究，输出为技术结构与公开数据整理，**不构成投资建议**。
