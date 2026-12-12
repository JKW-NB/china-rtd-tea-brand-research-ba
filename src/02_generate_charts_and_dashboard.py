"""
动态生成 5 张咨询级 PNG 业务图表 + 单文件 ECharts 交互式品牌战略与新品上市模拟器看板
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "outputs"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["text.parse_math"] = False

NAVY = "#1B365D"
BLUE = "#2B6CB0"
TEAL = "#0D9488"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE = "#64748B"
LIGHT_BG = "#F8FAFC"


def style_ax(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.set_axisbelow(True)


def chart_01_financials(summary: dict) -> None:
    nf = summary["financials"]["nongfu_trajectory"]
    peers = summary["financials"]["peers_2025"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)
    fig.patch.set_facecolor("white")

    # Panel 1: 农夫山泉 2023-2025 茶饮料 vs 包装水营收跃迁
    years = ["2023年", "2024年", "2025年"]
    water = [202.62, 159.52, 187.09]
    tea = nf["tea_rev_bn"]
    x = np.arange(len(years))
    w = 0.34

    b1 = ax1.bar(x - w / 2, water, width=w, color="#94A3B8", label="包装饮用水(亿元)")
    b2 = ax1.bar(x + w / 2, tea, width=w, color=TEAL, label="茶饮料/东方树叶引擎(亿元)")

    for bar in b1:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 4, f"{h:.1f}", ha="center", va="bottom", fontsize=9.5, color="#475569")
    for idx, bar in enumerate(b2):
        h = bar.get_height()
        share = nf["tea_share_pct"][idx]
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 4, f"{h:.1f}\n({share}%)", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=TEAL)

    ax1.set_xticks(x)
    ax1.set_xticklabels(years, fontsize=10.5)
    ax1.set_ylim(0, 265)
    ax1.set_ylabel("营业收入（亿元人民币）", fontsize=10)
    ax1.set_title("农夫山泉茶饮料连续两年超越包装水\n成为集团第一大收入引擎（2023–2025）", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    ax1.legend(loc="upper left", frameon=False, fontsize=9)
    style_ax(ax1)

    # Panel 2: 2025 四大上市饮料巨头毛利率 vs 净利率对比
    peer_df = pd.DataFrame(peers).sort_values("gross_margin_pct", ascending=False)
    names = peer_df["company"].tolist()
    gm = peer_df["gross_margin_pct"].tolist()
    nm = peer_df["net_margin_pct"].tolist()
    x2 = np.arange(len(names))

    b3 = ax2.bar(x2 - w / 2, gm, width=w, color=NAVY, label="整体毛利率(%)")
    b4 = ax2.bar(x2 + w / 2, nm, width=w, color=AMBER, label="归母净利率(%)")

    for bar in b3:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=NAVY)
    for bar in b4:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=AMBER)

    ax2.set_xticks(x2)
    ax2.set_xticklabels(names, fontsize=10)
    ax2.set_ylim(0, 74)
    ax2.set_ylabel("利润率（%）", fontsize=10)
    ax2.set_title("2025 年四大上市饮料巨头盈利剪刀差\n无糖茶高溢价与规模效应拉开 25pp+ 毛利鸿沟", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    ax2.legend(loc="upper right", frameon=False, fontsize=9)
    style_ax(ax2)

    fig.text(0.5, 0.01, "数据来源：农夫山泉(9633.HK)、东鹏饮料(605499.SH)、康师傅(0322.HK)、统一企业中国(0220.HK) 2023–2025 年官方年度业绩公告。", ha="center", fontsize=8.5, color=SLATE)
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    plt.savefig(FIG_DIR / "01_nongfu_tea_engine_and_peer_margins.png", dpi=200)
    plt.close()


def chart_02_market_shares(summary: dict) -> None:
    df = pd.DataFrame(summary["market_shares"])
    tea_df = df[df["track"] == "无糖即饮茶"].copy()
    herbal_df = df[df["track"] == "中式养生水"].copy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=200)
    fig.patch.set_facecolor("white")

    colors_tea = [NAVY, BLUE, TEAL, "#CBD5E1"]
    y1 = np.arange(len(tea_df))
    bars1 = ax1.barh(y1, tea_df["market_share_mid_pct"], color=colors_tea, height=0.55)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(tea_df["brand_group"], fontsize=10)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 92)
    ax1.set_xlabel("市场份额参考中值（%）", fontsize=10)
    ax1.set_title("无糖即饮茶（约 200 亿大盘）：单极垄断\n东方树叶市占 70%–75%+，正面强攻胜率极低", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    for bar, note in zip(bars1, tea_df["share_range_note"]):
        w_val = bar.get_width()
        ax1.text(w_val + 1.2, bar.get_y() + bar.get_height() / 2, f"~{w_val:.1f}%", va="center", fontsize=10, fontweight="bold", color=NAVY)
    style_ax(ax1)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.grid(axis="y", visible=False)

    colors_herbal = [TEAL, AMBER, "#94A3B8"]
    y2 = np.arange(len(herbal_df))
    bars2 = ax2.barh(y2, herbal_df["market_share_mid_pct"], color=colors_herbal, height=0.5)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(herbal_df["brand_group"], fontsize=10)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 75)
    ax2.set_xlabel("市场份额参考中值（%）", fontsize=10)
    ax2.set_title("中式养生水（2028 预计破百亿）：品质洗牌 2.0\n元气森林占 50%+，二线与跨界仍存差异化窗口", fontsize=11.5, fontweight="bold", color=TEAL, pad=12)
    for bar in bars2:
        w_val = bar.get_width()
        ax2.text(w_val + 1.2, bar.get_y() + bar.get_height() / 2, f"~{w_val:.1f}%", va="center", fontsize=10, fontweight="bold", color=NAVY)
    style_ax(ax2)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.grid(axis="y", visible=False)

    fig.text(0.5, 0.01, "数据来源：马上赢(MassNow)、尼尔森IQ、前瞻产业研究院 2024–2025 公开行业监测中值区间汇总。", ha="center", fontsize=8.5, color=SLATE)
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    plt.savefig(FIG_DIR / "02_dual_track_market_share_structure.png", dpi=200)
    plt.close()


def chart_03_sku_pricing(summary: dict) -> None:
    df = pd.DataFrame(summary["sku_pricing"]["skus"])
    df["label"] = df["brand"].str.replace("农夫山泉·", "") + " " + df["volume_ml"].astype(str) + "ml"
    df = df.sort_values("list_price_per_100ml", ascending=True)

    fig, ax = plt.subplots(figsize=(11.5, 5.8), dpi=200)
    fig.patch.set_facecolor("white")

    y = np.arange(len(df))
    h = 0.36
    ax.barh(y - h / 2, df["list_price_per_100ml"], height=h, color=NAVY, label="便利店常规标价折算（元/100ml）")
    ax.barh(y + h / 2, df["promo_price_per_100ml"], height=h, color=TEAL, label="高频促销/电商整箱折算（元/100ml）")

    for i, (_, row) in enumerate(df.iterrows()):
        ax.text(row["list_price_per_100ml"] + 0.02, i - h / 2, f"{row['list_price_per_100ml']:.2f}元", va="center", fontsize=8.8, color=NAVY, fontweight="bold")
        ax.text(row["promo_price_per_100ml"] + 0.02, i + h / 2, f"{row['promo_price_per_100ml']:.2f}元", va="center", fontsize=8.8, color=TEAL)

    ax.axvline(0.80, color=CORAL, linestyle="--", linewidth=1.2, alpha=0.8)
    ax.text(0.81, 0.35, "0.80元/100ml\n大瓶水替性价比分界线", color=CORAL, fontsize=9, fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(df["label"], fontsize=9.8)
    ax.set_xlim(0, 1.48)
    ax.set_xlabel("折算每 100ml 价格（元）", fontsize=10)
    ax.set_title("头部竞品 SKU 百毫升单价矩阵：900ml/1L 大瓶装形成降维性价比壁垒\n（东方树叶 900ml 较 500ml 便利店标价每百毫升直降 28.0%，整箱直降 44.0%）", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=9)
    style_ax(ax)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.grid(axis="y", visible=False)

    plt.tight_layout()
    plt.savefig(FIG_DIR / "03_sku_price_per_100ml_matrix.png", dpi=200)
    plt.close()


def chart_04_unit_economics(summary: dict) -> None:
    models = pd.DataFrame(summary["unit_economics"]["models"])
    labels = [
        "头部自建厂\n500ml (5.0元)",
        "头部自建厂大瓶\n900ml (6.5元)",
        "新锐OEM代工\n500ml (5.5元)",
        "提案新品:茶+草本\n500ml (5.5元)",
    ]

    channel_cut = models["retail_price"] - models["ex_factory_tax_incl"]
    vat = models["ex_factory_tax_incl"] - models["ex_factory_net"]
    bom = models["bom_and_mfg_cost"]
    opex = models["logistics_and_promo"]
    profit = models["operating_profit"]

    fig, ax = plt.subplots(figsize=(11.2, 5.6), dpi=200)
    fig.patch.set_facecolor("white")

    x = np.arange(len(labels))
    w = 0.48
    p1 = ax.bar(x, channel_cut, width=w, color="#CBD5E1", label="便利店+经销渠道综合毛利扣点")
    p2 = ax.bar(x, vat, width=w, bottom=channel_cut, color="#94A3B8", label="增值税(13%)")
    b2 = channel_cut + vat
    p3 = ax.bar(x, bom, width=w, bottom=b2, color=AMBER, label="制造BOM与灌装成本(包材+原液+加工)")
    b3 = b2 + bom
    p4 = ax.bar(x, opex, width=w, bottom=b3, color=BLUE, label="物流与营销促销费用")
    b4 = b3 + opex
    p5 = ax.bar(x, profit, width=w, bottom=b4, color=TEAL, label="单瓶税前营业利润(元)")

    for i in range(len(labels)):
        tot = models.loc[i, "retail_price"]
        gm = models.loc[i, "gross_margin_pct"]
        op = models.loc[i, "operating_profit"]
        ax.text(i, tot + 0.14, f"出厂毛利率 {gm:.1f}%\n单瓶净利 {op:.2f}元", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=NAVY)
        ax.text(i, channel_cut.iloc[i] / 2, f"{channel_cut.iloc[i]:.2f}", ha="center", va="center", fontsize=8.5, color="#334155")
        ax.text(i, b2.iloc[i] + bom.iloc[i] / 2, f"{bom.iloc[i]:.2f}", ha="center", va="center", fontsize=8.5, color="white", fontweight="bold")
        ax.text(i, b4.iloc[i] + profit.iloc[i] / 2, f"{profit.iloc[i]:.2f}", ha="center", va="center", fontsize=8.5, color="white", fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylim(0, 7.8)
    ax.set_ylabel("单瓶零售价价值链拆解（元/瓶）", fontsize=10)
    ax.set_title("单瓶生意账（Unit Economics P&L）对比：为什么新品牌打价格战必亏？\n（行业基准模型假设：新锐 OEM 渠道扣点与制造成本双高，须靠 5.5 元档差异化守住 ~49% 毛利）", fontsize=11.2, fontweight="bold", color=NAVY, pad=12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False, fontsize=8.8)
    style_ax(ax)

    plt.tight_layout(rect=[0, 0.06, 1, 1])
    plt.savefig(FIG_DIR / "04_single_bottle_unit_economics_pnl.png", dpi=200)
    plt.close()


def chart_05_breakeven_psd(summary: dict) -> None:
    bm = pd.DataFrame(summary["unit_economics"]["breakeven_matrix"])
    budgets = bm["fixed_budget_wan"].tolist()
    ucs = [0.90, 1.10, 1.30, 1.50]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=200)
    fig.patch.set_facecolor("white")

    palette = [CORAL, AMBER, BLUE, TEAL]
    for uc, col in zip(ucs, palette):
        bottles = bm[f"uc_{uc:.2f}_bottles_wan"].tolist()
        psds = bm[f"uc_{uc:.2f}_psd"].tolist()
        ax1.plot(budgets, bottles, marker="o", linewidth=2.3, color=col, label=f"单瓶边际贡献 {uc:.2f}元")
        ax2.plot(budgets, psds, marker="s", linewidth=2.3, color=col, label=f"单瓶边际贡献 {uc:.2f}元")
        for x_val, y_b, y_p in zip(budgets, bottles, psds):
            if uc in (0.90, 1.30):
                ax1.annotate(f"{y_b:.0f}万", (x_val, y_b), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8.5, color=col)
                ax2.annotate(f"{y_p:.1f}", (x_val, y_p), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8.5, color=col)

    ax1.set_xticks(budgets)
    ax1.set_xlabel("首年上市固定营销/进场投入（万元）", fontsize=10)
    ax1.set_ylabel("盈亏平衡所需销量（万瓶）", fontsize=10)
    ax1.set_title("新品上市 Break-even 销量门槛\n固定预算越高，低毛利 SKU 越难回本", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    ax1.legend(loc="upper left", frameon=False, fontsize=9)
    style_ax(ax1)

    ax2.axhspan(1.5, 2.5, color="#DCFCE7", alpha=0.55, label="便利店健康存活 PSD 区间 (1.5–2.5瓶/店/天)")
    ax2.set_xticks(budgets)
    ax2.set_xlabel("首年上市固定营销/进场投入（万元）", fontsize=10)
    ax2.set_ylabel("所需单店日均动销 PSD（瓶/店/天）", fontsize=10)
    ax2.set_title("按 5,000 家便利店 × 180 天旺季折算 PSD\n单瓶贡献 1.30元 时，500万预算需 4.3 瓶/店/天回本", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    ax2.legend(loc="upper left", frameon=False, fontsize=8.5)
    style_ax(ax2)

    fig.text(0.5, 0.01, "注：单瓶边际贡献 = 不含税出厂净收入 - 制造BOM - 变动履约费；500万投入含开模、核心系统进场陈列及首波社媒种草，首年试点建议控在 300–500万区间。", ha="center", fontsize=8.5, color=SLATE)
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    plt.savefig(FIG_DIR / "05_launch_breakeven_psd_matrix.png", dpi=200)
    plt.close()


def build_interactive_dashboard(summary: dict) -> None:
    data_json = json.dumps(summary, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>中国无糖茶与中式养生水：品牌竞争与新品上市模拟看板</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
<style>
  :root {{ --navy:#1B365D; --teal:#0D9488; --amber:#D97706; --bg:#F1F5F9; --card:#FFFFFF; --text:#1E293B; --muted:#64748B; }}
  * {{ box-sizing:border-box; margin:0; padding:0; font-family:"Microsoft YaHei","PingFang SC",sans-serif; }}
  body {{ background:var(--bg); color:var(--text); padding:24px; line-height:1.5; }}
  .container {{ max-width:1360px; margin:0 auto; }}
  .header {{ background:linear-gradient(135deg,#1B365D 0%,#0F4C5C 100%); color:#fff; padding:26px 32px; border-radius:14px; margin-bottom:20px; box-shadow:0 8px 24px rgba(15,23,42,.12); }}
  .header h1 {{ font-size:24px; margin-bottom:6px; }}
  .header p {{ font-size:13.5px; opacity:.88; }}
  .kpi-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:20px; }}
  .kpi {{ background:var(--card); border-radius:12px; padding:18px 20px; box-shadow:0 2px 10px rgba(15,23,42,.05); border-left:4px solid var(--teal); }}
  .kpi .label {{ font-size:12.5px; color:var(--muted); margin-bottom:4px; }}
  .kpi .val {{ font-size:24px; font-weight:700; color:var(--navy); }}
  .kpi .sub {{ font-size:12px; color:var(--teal); margin-top:4px; }}
  .grid-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; margin-bottom:20px; }}
  .card {{ background:var(--card); border-radius:12px; padding:20px 22px; box-shadow:0 2px 10px rgba(15,23,42,.05); }}
  .card h2 {{ font-size:15.5px; color:var(--navy); margin-bottom:12px; border-bottom:1px solid #E2E8F0; padding-bottom:8px; }}
  .chart {{ width:100%; height:350px; }}
  .sim-grid {{ display:grid; grid-template-columns:1.1fr 1fr; gap:24px; align-items:center; }}
  .slider-row {{ margin-bottom:14px; }}
  .slider-row label {{ display:flex; justify-content:space-between; font-size:13px; font-weight:600; color:var(--navy); margin-bottom:4px; }}
  .slider-row input[type=range] {{ width:100%; accent-color:var(--teal); }}
  .sim-result {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
  .res-box {{ background:#F8FAFC; border:1px solid #E2E8F0; border-radius:10px; padding:16px; text-align:center; }}
  .res-box .r-label {{ font-size:12.5px; color:var(--muted); }}
  .res-box .r-val {{ font-size:24px; font-weight:700; color:var(--navy); margin-top:4px; }}
  .res-box.highlight {{ background:#F0FDFA; border-color:#99F6E4; }}
  .res-box.highlight .r-val {{ color:var(--teal); }}
  .footer {{ text-align:center; font-size:12px; color:var(--muted); margin-top:16px; }}
  @media (max-width:960px) {{ .kpi-grid,.grid-2,.sim-grid {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>中国无糖茶与中式养生水：品牌竞争格局与新品上市模拟器</h1>
    <p>数据基线：农夫山泉 / 康师傅 / 统一 / 东鹏 2023–2025 官方年报 · 马上赢 / 尼尔森 / 前瞻产业研究院公开监测 · 单瓶 P&amp;L 与 PSD 盈亏平衡交互推演</p>
  </div>

  <div class="kpi-grid">
    <div class="kpi"><div class="label">农夫山泉 2025 茶饮料营收</div><div class="val">215.96 亿元</div><div class="sub">同比 +29.0%，占比 41.1% 稳居第一</div></div>
    <div class="kpi" style="border-left-color:#1B365D;"><div class="label">农夫山泉 2025 毛利率 / 净利率</div><div class="val">60.5% / 30.2%</div><div class="sub">显著高于传统饮品巨头 (33%–35%)</div></div>
    <div class="kpi" style="border-left-color:#D97706;"><div class="label">无糖茶 vs 养生水头部份额</div><div class="val">~72.5% vs ~54%</div><div class="sub">无糖茶单极垄断 · 养生水 2.0 洗牌期</div></div>
    <div class="kpi" style="border-left-color:#DC2626;"><div class="label">东方树叶 900ml 百毫升降幅</div><div class="val">-28.0% / -44.0%</div><div class="sub">便利店 0.72元 · 整箱 0.56元/100ml</div></div>
  </div>

  <div class="grid-2">
    <div class="card"><h2>一、 2025 四大上市饮料巨头毛利率与净利率对比</h2><div id="c1" class="chart"></div></div>
    <div class="card"><h2>二、 头部竞品 SKU 折算每 100ml 价格带矩阵</h2><div id="c2" class="chart"></div></div>
  </div>

  <div class="card" style="margin-bottom:20px;">
    <h2>三、 新品上市单瓶生意账（Unit Economics）与便利店 PSD 盈亏平衡实时模拟器</h2>
    <div class="sim-grid">
      <div>
        <div class="slider-row"><label><span>终端便利店零售价（元/瓶）</span><span id="v_price">5.50 元</span></label><input id="s_price" type="range" min="4.0" max="8.0" step="0.5" value="5.5" /></div>
        <div class="slider-row"><label><span>渠道综合扣点（便利店+经销，%）</span><span id="v_take">44%</span></label><input id="s_take" type="range" min="35" max="55" step="1" value="44" /></div>
        <div class="slider-row"><label><span>单瓶制造 BOM + OEM 灌装成本（元）</span><span id="v_bom">1.38 元</span></label><input id="s_bom" type="range" min="0.90" max="2.20" step="0.02" value="1.38" /></div>
        <div class="slider-row"><label><span>首年固定上市投入（开模+进场+种草，万元）</span><span id="v_budget">400 万元</span></label><input id="s_budget" type="range" min="150" max="1200" step="50" value="400" /></div>
        <div class="slider-row"><label><span>首批试点铺货便利店数（家，按 180 天旺季算）</span><span id="v_stores">5000 家</span></label><input id="s_stores" type="range" min="1000" max="15000" step="500" value="5000" /></div>
      </div>
      <div class="sim-result">
        <div class="res-box"><div class="r-label">品牌不含税出厂净收入</div><div class="r-val" id="o_ex">2.73 元</div></div>
        <div class="res-box highlight"><div class="r-label">品牌出厂毛利率</div><div class="r-val" id="o_gm">49.4%</div></div>
        <div class="res-box"><div class="r-label">盈亏平衡销量（扣 0.22元变动履约）</div><div class="r-val" id="o_vol">354 万瓶</div></div>
        <div class="res-box highlight"><div class="r-label">所需单店日均动销（PSD）</div><div class="r-val" id="o_psd">3.93 瓶/天</div></div>
      </div>
    </div>
  </div>

  <div class="footer">中国即饮无糖茶与中式养生水品牌研究项目 · 单文件离线可运行看板（单瓶模型参数为行业基准假设，供新品上市敏感性推演）</div>
</div>

<script>
const DATA = {data_json};

// Chart 1: Peer margins
const peers = DATA.financials.peers_2025.slice().sort((a,b)=>b.gross_margin_pct-a.gross_margin_pct);
const c1 = echarts.init(document.getElementById('c1'));
c1.setOption({{
  tooltip: {{ trigger: 'axis', axisPointer: {{ type: 'shadow' }} }},
  legend: {{ top: 6, left: 'center' }},
  grid: {{ top: 52, left: 48, right: 24, bottom: 32 }},
  xAxis: {{ type: 'category', data: peers.map(p=>p.company) }},
  yAxis: {{ type: 'value', name: '利润率(%)', nameGap: 12, max: 70 }},
  series: [
    {{ name: '整体毛利率(%)', type: 'bar', data: peers.map(p=>p.gross_margin_pct), itemStyle:{{ color:'#1B365D', borderRadius:[4,4,0,0] }}, barMaxWidth:34 }},
    {{ name: '归母净利率(%)', type: 'bar', data: peers.map(p=>p.net_margin_pct), itemStyle:{{ color:'#D97706', borderRadius:[4,4,0,0] }}, barMaxWidth:34 }}
  ]
}});

// Chart 2: SKU per 100ml
const skus = DATA.sku_pricing.skus.slice().sort((a,b)=>a.list_price_per_100ml-b.list_price_per_100ml);
const c2 = echarts.init(document.getElementById('c2'));
c2.setOption({{
  tooltip: {{ trigger: 'axis', axisPointer: {{ type: 'shadow' }} }},
  legend: {{ top: 6, left: 'center' }},
  grid: {{ top: 52, left: 155, right: 24, bottom: 28 }},
  xAxis: {{ type: 'value', name: '元/100ml', max: 1.4 }},
  yAxis: {{ type: 'category', data: skus.map(s=>s.brand.replace('农夫山泉·','')+' '+s.volume_ml+'ml') }},
  series: [
    {{ name: '便利店标价', type: 'bar', data: skus.map(s=>s.list_price_per_100ml), itemStyle:{{ color:'#1B365D' }} }},
    {{ name: '促销/整箱价', type: 'bar', data: skus.map(s=>s.promo_price_per_100ml), itemStyle:{{ color:'#0D9488' }} }}
  ]
}});

// Live simulator
function recalc() {{
  const price = parseFloat(document.getElementById('s_price').value);
  const take = parseFloat(document.getElementById('s_take').value) / 100;
  const bom = parseFloat(document.getElementById('s_bom').value);
  const budget = parseFloat(document.getElementById('s_budget').value);
  const stores = parseFloat(document.getElementById('s_stores').value);

  document.getElementById('v_price').textContent = price.toFixed(2) + ' 元';
  document.getElementById('v_take').textContent = Math.round(take*100) + '%';
  document.getElementById('v_bom').textContent = bom.toFixed(2) + ' 元';
  document.getElementById('v_budget').textContent = budget + ' 万元';
  document.getElementById('v_stores').textContent = stores + ' 家';

  const exNet = (price * (1 - take)) / 1.13;
  const gm = ((exNet - bom) / exNet) * 100;
  const unitContrib = exNet - bom - 0.22;

  document.getElementById('o_ex').textContent = exNet.toFixed(2) + ' 元';
  document.getElementById('o_gm').textContent = gm.toFixed(1) + '%';

  if (unitContrib <= 0.05) {{
    document.getElementById('o_vol').textContent = '无法回本';
    document.getElementById('o_psd').textContent = '单瓶负贡献';
  }} else {{
    const volWan = budget / unitContrib;
    const psd = (volWan * 10000) / (stores * 180);
    document.getElementById('o_vol').textContent = volWan.toFixed(0) + ' 万瓶';
    document.getElementById('o_psd').textContent = psd.toFixed(2) + ' 瓶/天';
  }}
}}
['s_price','s_take','s_bom','s_budget','s_stores'].forEach(id=>document.getElementById(id).addEventListener('input', recalc));
recalc();
window.addEventListener('resize', ()=>{{ c1.resize(); c2.resize(); }});
</script>
</body>
</html>
"""
    with open(OUT_DIR / "beverage_brand_dashboard.html", "w", encoding="utf-8") as f:
        f.write(html)
    docs_dir = ROOT / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    with open(docs_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"交互式看板已生成至: {OUT_DIR / 'beverage_brand_dashboard.html'} 及 {docs_dir / 'index.html'}")


def main() -> None:
    with open(OUT_DIR / "verified_metrics_summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)

    chart_01_financials(summary)
    chart_02_market_shares(summary)
    chart_03_sku_pricing(summary)
    chart_04_unit_economics(summary)
    chart_05_breakeven_psd(summary)
    build_interactive_dashboard(summary)
    print("全部 5 张 PNG 图表与交互看板已成功生成。")


if __name__ == "__main__":
    main()
