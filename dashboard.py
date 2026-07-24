"""Qlib Dashboard - A lightweight web interface for Qlib"""

import io, base64, json, pathlib, tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from flask import Flask, render_template_string
import qlib
from qlib.constant import REG_CN

app = Flask(__name__)

# Global cache
qlib_initialized = False
cached_data = {}

def ensure_qlib():
    global qlib_initialized
    if not qlib_initialized:
        qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region=REG_CN)
        qlib_initialized = True

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, bbox_inches="tight")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()

@app.route("/")
def index():
    ensure_qlib()
    from qlib.data import D

    data_dir = pathlib.Path.home() / ".qlib/qlib_data/cn_data"
    cal = D.calendar(freq="day")
    codes = [line.strip().split()[0] for line in (data_dir / "instruments/csi300.txt").read_text().splitlines() if line.strip()]

    # Sample data
    fields = ["$close", "$volume", "$vwap"]
    df = D.features(codes[:5], fields, "2020-01-02", "2020-01-15", freq="day")
    
    n_days = df.groupby("instrument").apply(len).max() if len(df) > 0 else 0

    # Price chart for first stock
    fig1, ax1 = plt.subplots(figsize=(8, 3))
    df_close = df.xs("$close", axis=1, level=1) if len(df.columns.get_level_values(1).unique()) > 1 else df
    if len(df_close.columns) > 0:
        for col in df_close.columns[:3]:
            vals = df_close[col].dropna()
            if len(vals) > 0:
                ax1.plot(range(len(vals)), vals.values, label=col, marker="o")
        ax1.set_title("Sample Stock Close Prices (Jan 2020)")
        ax1.set_ylabel("Price")
        ax1.legend()
        ax1.grid(True, alpha=0.3)
    chart1 = fig_to_b64(fig1)
    plt.close(fig1)

    # Volume chart
    fig2, ax2 = plt.subplots(figsize=(8, 2.5))
    df_vol = df.xs("$volume", axis=1, level=1) if len(df.columns.get_level_values(1).unique()) > 1 else df
    if len(df_vol.columns) > 0:
        for col in df_vol.columns[:3]:
            vals = df_vol[col].dropna()
            if len(vals) > 0:
                ax2.bar(range(len(vals)), vals.values / 1e6, alpha=0.6, label=col)
        ax2.set_title("Trading Volume (million shares)")
        ax2.set_ylabel("Volume (M)")
        ax2.legend()
        ax2.grid(True, alpha=0.3)
    chart2 = fig_to_b64(fig2)
    plt.close(fig2)

    # Feature computation sample
    feat_fields = ["Mean($close, 5)", "Std($close, 5)", "Ref($close, -1)/Ref($close, 0)-1"]
    df_feat = D.features(codes[:3], feat_fields, "2020-01-02", "2020-01-20", freq="day")
    
    if len(df_feat) > 0:
        fig3, axes = plt.subplots(1, 3, figsize=(10, 3))
        for idx, (col, ax) in enumerate(zip(df_feat.columns.get_level_values(1).unique(), axes)):
            vals = df_feat.xs(col, axis=1, level=1).iloc[:, 0].dropna()
            if len(vals) > 0:
                ax.plot(range(len(vals)), vals.values, marker=".", color=f"C{idx}")
                ax.set_title(str(col)[:25])
                ax.grid(True, alpha=0.3)
        fig3.tight_layout()
        chart3 = fig_to_b64(fig3)
        plt.close(fig3)
    else:
        chart3 = ""

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="utf-8"><title>Qlib 看板</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:-apple-system,sans-serif; background:#f5f6fa; color:#2d3436; }}
.header {{ background:linear-gradient(135deg,#0984e3,#6c5ce7); color:#fff; padding:30px 40px; }}
.header h1 {{ font-size:28px; margin-bottom:6px; }}
.header p {{ opacity:0.85; font-size:14px; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; padding:24px 40px; }}
.card {{ background:#fff; border-radius:8px; padding:20px; box-shadow:0 2px 8px rgba(0,0,0,0.06); }}
.card h3 {{ font-size:12px; text-transform:uppercase; color:#636e72; margin-bottom:8px; }}
.card .num {{ font-size:32px; font-weight:700; color:#2d3436; }}
.card .sub {{ font-size:13px; color:#636e72; margin-top:4px; }}
.section {{ padding:0 40px 24px; }}
.section h2 {{ font-size:18px; margin-bottom:12px; color:#2d3436; }}
.chart {{ background:#fff; border-radius:8px; padding:16px; box-shadow:0 2px 8px rgba(0,0,0,0.06); margin-bottom:16px; }}
.chart img {{ width:100%; height:auto; }}
.data-table {{ background:#fff; border-radius:8px; box-shadow:0 2px 8px rgba(0,0,0,0.06); overflow-x:auto; }}
table {{ width:100%; border-collapse:collapse; font-size:13px; }}
th {{ background:#f8f9fa; text-align:left; padding:10px 12px; border-bottom:2px solid #dee2e6; }}
td {{ padding:8px 12px; border-bottom:1px solid #eee; }}
tr:hover td {{ background:#f8f9fa; }}
.features {{ padding:24px 40px; display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:16px; }}
.feature-card {{ background:#fff; border-radius:8px; padding:16px; box-shadow:0 2px 8px rgba(0,0,0,0.06); }}
.feature-card h4 {{ font-size:13px; color:#0984e3; margin-bottom:4px; }}
.feature-card p {{ font-size:12px; color:#636e72; }}
</style></head>
<body>
<div class="header">
    <h1>Qlib 量化投资平台</h1>
    <p>版本 {qlib.__version__} &middot; Python 3.14 &middot; Windows</p>
</div>

<div class="grid">
    <div class="card">
        <h3>股票池</h3>
        <div class="num">{len(codes)}</div>
        <div class="sub">沪深300 成分股</div>
    </div>
    <div class="card">
        <h3>交易日</h3>
        <div class="num">{len(cal)}</div>
        <div class="sub">{str(cal[0])[:10]} ~ {str(cal[-1])[:10]}</div>
    </div>
    <div class="card">
        <h3>数据频率</h3>
        <div class="num">日线</div>
        <div class="sub">~270MB 压缩数据</div>
    </div>
    <div class="card">
        <h3>模型</h3>
        <div class="num">30+</div>
        <div class="sub">LGB/XGB/LSTM/Transformer</div>
    </div>
</div>

<div class="section">
    <h2>市场数据预览</h2>
    <div class="chart"><img src="data:image/png;base64,{chart1}" alt="price chart"></div>
    <div class="chart"><img src="data:image/png;base64,{chart2}" alt="volume chart"></div>
</div>

<div class="section">
    <h2>因子计算示例</h2>
    <div class="chart"><img src="data:image/png;base64,{chart3}" alt="features chart"></div>
</div>

<div class="section">
    <h2>原始数据</h2>
    <div class="data-table">
        {df.head(20).to_html(classes="", border=0) if len(df) > 0 else "<p style='padding:16px'>暂无数据</p>"}
    </div>
</div>

<div class="section">
    <h2>Qlib 能力矩阵</h2>
    <div class="features">
        <div class="feature-card"><h4>数据引擎</h4><p>日频/分钟频数据，158个Alpha因子，自定义算子</p></div>
        <div class="feature-card"><h4>模型库</h4><p>LightGBM、XGBoost、LSTM、GRU、Transformer、GATs等</p></div>
        <div class="feature-card"><h4>回测系统</h4><p>模拟执行器、TopK策略、手续费/涨跌停、组合归因</p></div>
        <div class="feature-card"><h4>实验管理</h4><p>基于MLflow，支持实验追踪、模型对比、结果可视化</p></div>
        <div class="feature-card"><h4>强化学习</h4><p>订单执行RL框架（PPO/OPDS）</p></div>
        <div class="feature-card"><h4>风险管理</h4><p>结构化协方差、压缩估计、Barra风格因子</p></div>
        <div class="feature-card"><h4>在线服务</h4><p>模型滚动更新、在线预测API</p></div>
        <div class="feature-card"><h4>超参搜索</h4><p>自动化超参调优Pipeline</p></div>
    </div>
</div>
</body></html>"""
    return html

if __name__ == "__main__":
    import webbrowser
    port = 8765
    url = f"http://127.0.0.1:{port}"
    webbrowser.open(url)
    print(f"Qlib Dashboard running at: {url}")
    app.run(host="127.0.0.1", port=port, debug=False)