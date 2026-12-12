"""
中国无糖茶与中式养生水品牌研究：财务对标、SKU 价格带、单瓶生意账（UE）与新品上市 Break-even 模型
所有路径基于脚本相对位置自动推导，无本机绝对路径硬编码。
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_and_analyze_financials() -> dict:
    df = pd.read_csv(DATA_DIR / "listed_beverage_financials_2023_2025.csv")
    nf = df[df["company"] == "农夫山泉"].sort_values("year")
    nf_2023, nf_2024, nf_2025 = nf.iloc[0], nf.iloc[1], nf.iloc[2]

    tea_share_2023 = round(nf_2023["tea_rev_bn"] / nf_2023["total_rev_bn"] * 100, 1)
    tea_share_2024 = round(nf_2024["tea_rev_bn"] / nf_2024["total_rev_bn"] * 100, 1)
    tea_share_2025 = round(nf_2025["tea_rev_bn"] / nf_2025["total_rev_bn"] * 100, 1)

    tea_yoy_2024 = round((nf_2024["tea_rev_bn"] / nf_2023["tea_rev_bn"] - 1) * 100, 1)
    tea_yoy_2025 = round((nf_2025["tea_rev_bn"] / nf_2024["tea_rev_bn"] - 1) * 100, 1)

    peers_2025 = df[df["year"] == 2025].copy()
    return {
        "nongfu_trajectory": {
            "years": [2023, 2024, 2025],
            "total_rev_bn": [float(nf_2023["total_rev_bn"]), float(nf_2024["total_rev_bn"]), float(nf_2025["total_rev_bn"])],
            "tea_rev_bn": [float(nf_2023["tea_rev_bn"]), float(nf_2024["tea_rev_bn"]), float(nf_2025["tea_rev_bn"])],
            "tea_share_pct": [tea_share_2023, tea_share_2024, tea_share_2025],
            "tea_yoy_pct": [83.3, tea_yoy_2024, tea_yoy_2025],
            "gross_margin_pct": [float(nf_2023["gross_margin_pct"]), float(nf_2024["gross_margin_pct"]), float(nf_2025["gross_margin_pct"])],
            "sales_exp_ratio_pct": [float(nf_2023["sales_exp_ratio_pct"]), float(nf_2024["sales_exp_ratio_pct"]), float(nf_2025["sales_exp_ratio_pct"])],
            "net_margin_pct": [float(nf_2023["net_margin_pct"]), float(nf_2024["net_margin_pct"]), float(nf_2025["net_margin_pct"])],
        },
        "peers_2025": peers_2025[
            ["company", "ticker", "total_rev_bn", "beverage_rev_bn", "gross_margin_pct", "net_margin_pct"]
        ].to_dict(orient="records"),
    }


def analyze_sku_pricing() -> dict:
    df = pd.read_csv(DATA_DIR / "competitor_sku_pricing_matrix.csv")
    df["list_price_per_100ml"] = (df["cvs_list_price"] / df["volume_ml"] * 100).round(2)
    df["promo_price_per_100ml"] = (df["promo_or_case_price"] / df["volume_ml"] * 100).round(2)
    df["promo_discount_pct"] = ((1 - df["promo_or_case_price"] / df["cvs_list_price"]) * 100).round(1)
    df.to_csv(OUT_DIR / "sku_pricing_enriched.csv", index=False, encoding="utf-8-sig")

    # 对比东方树叶 500ml vs 900ml 百毫升单价降幅
    df_500 = df[(df["brand"] == "农夫山泉·东方树叶") & (df["volume_ml"] == 500)].iloc[0]
    df_900 = df[(df["brand"] == "农夫山泉·东方树叶") & (df["volume_ml"] == 900)].iloc[0]
    big_bottle_savings_list = round((1 - df_900["list_price_per_100ml"] / df_500["list_price_per_100ml"]) * 100, 1)
    big_bottle_savings_case = round((1 - df_900["promo_price_per_100ml"] / df_500["list_price_per_100ml"]) * 100, 1)

    return {
        "sku_count": int(len(df)),
        "df_500_vs_900_savings_pct": {
            "cvs_list_saving_pct": big_bottle_savings_list,
            "case_vs_500_list_saving_pct": big_bottle_savings_case,
        },
        "skus": df.to_dict(orient="records"),
    }


def build_unit_economics_model() -> dict:
    """
    单瓶生意账（Unit Economics P&L）行业模型测算（明确标注为公开行业基准假设，非单一企业机密账本）。
    口径说明：
    - 便利店渠道终端零售价含 13% 增值税；便利店+经销商综合渠道毛利/扣点通常在 40%-48%（此处基准假设：头部强议价 40%，新锐品牌 46%）。
    - 品牌不含税出厂净收入 = 零售价 * (1 - 渠道综合扣点) / 1.13。
    - 制造 BOM 成本含：PET 瓶胚/瓶盖/标贴包材 + 茶叶/草本原液 + 无菌冷灌装加工与损耗。
    """
    scenarios = [
        {
            "model_name": "头部自建厂标杆 (500ml 常规装)",
            "retail_price": 5.00,
            "channel_take_rate": 0.40,  # 强品牌议价能力，综合渠道扣点低
            "bom_and_mfg_cost": 1.05,   # 自建无菌冷灌装线+规模采购
            "logistics_and_promo": 0.50,  # 约占出厂收入 18.8%（贴合农夫2025销售费用率18.6%）
            "note": "对标农夫山泉自建水源与无菌线模式（理论出厂毛利率约 60.5%）",
        },
        {
            "model_name": "头部自建厂大瓶装 (900ml 水替)",
            "retail_price": 6.50,
            "channel_take_rate": 0.38,
            "bom_and_mfg_cost": 1.48,   # 大瓶包材/原液略增但单毫升摊薄极低
            "logistics_and_promo": 0.65,
            "note": "单瓶绝对毛利更高，以低百毫升单价挤压竞品货架",
        },
        {
            "model_name": "新锐 OEM 代工品牌 (500ml 常规装)",
            "retail_price": 5.50,
            "channel_take_rate": 0.46,  # 便利店进场+经销让利更高
            "bom_and_mfg_cost": 1.45,   # OEM 无菌冷灌装代工费+小批量包材+草本原料溢价
            "logistics_and_promo": 0.78,  # 初期社媒种草与动销促销费率约 30%
            "note": "典型新消费品牌初期 OEM 代工账本（出厂毛利率约 44.8%）",
        },
        {
            "model_name": "提案新品：茶+草本轻养生 (500ml)",
            "retail_price": 5.50,
            "channel_take_rate": 0.44,  # 聚焦核心区域精品便利店+电商直营拉平综合扣点
            "bom_and_mfg_cost": 1.38,   # 熟化茶底+真材草本浓缩液，通过标准瓶型控包材
            "logistics_and_promo": 0.68,  # 约 25% 营销与物流费率（社媒精准种草+换购）
            "note": "目标出厂毛利率约 49.4%，为首年试点留出安全边际",
        },
    ]

    results = []
    for s in scenarios:
        ex_factory_tax_incl = round(s["retail_price"] * (1 - s["channel_take_rate"]), 2)
        ex_factory_net = round(ex_factory_tax_incl / 1.13, 2)
        gross_profit = round(ex_factory_net - s["bom_and_mfg_cost"], 2)
        gross_margin_pct = round(gross_profit / ex_factory_net * 100, 1)
        operating_profit = round(gross_profit - s["logistics_and_promo"], 2)
        operating_margin_pct = round(operating_profit / ex_factory_net * 100, 1)
        results.append(
            {
                **s,
                "ex_factory_tax_incl": ex_factory_tax_incl,
                "ex_factory_net": ex_factory_net,
                "gross_profit": gross_profit,
                "gross_margin_pct": gross_margin_pct,
                "operating_profit": operating_profit,
                "operating_margin_pct": operating_margin_pct,
            }
        )

    # Break-even 盈亏平衡矩阵：针对提案新品（不同单瓶边际贡献 vs 不同首年固定投入）
    # 边际贡献 = 不含税出厂净收入 - 制造BOM - 单瓶变动履约(约0.22元)
    # 固定投入涵盖：新品研发开模、核心便利店进场陈列费、首波小红书/抖音内容种草与达人预算
    fixed_budgets_wan = [300, 500, 800, 1200]  # 万元
    unit_contrib_list = [0.90, 1.10, 1.30, 1.50]  # 元/瓶
    pilot_stores = 5000  # 假设华东/华南核心便利店首批铺货 5,000 家，观察 180 天旺季动销

    breakeven_matrix = []
    for budget in fixed_budgets_wan:
        row = {"fixed_budget_wan": budget}
        for uc in unit_contrib_list:
            bottles_wan = round(budget / uc, 1)  # 万瓶
            psd_180d = round((bottles_wan * 10000) / (pilot_stores * 180), 2)
            row[f"uc_{uc:.2f}_bottles_wan"] = bottles_wan
            row[f"uc_{uc:.2f}_psd"] = psd_180d
        breakeven_matrix.append(row)

    pd.DataFrame(results).to_csv(OUT_DIR / "unit_economics_models.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(breakeven_matrix).to_csv(OUT_DIR / "launch_breakeven_matrix.csv", index=False, encoding="utf-8-sig")

    return {
        "disclaimer": "单瓶 P&L 为基于上市公司年报毛利/费率基准与饮料行业常规渠道扣点搭建的模型假设，用于商业推演与敏感性分析。",
        "models": results,
        "breakeven_assumption": {
            "pilot_stores": pilot_stores,
            "season_days": 180,
            "note": "以 5,000 家便利店 180 天旺季（约 6 个月）测算盈亏平衡所需单店日均动销（PSD，瓶/店/天）。",
        },
        "breakeven_matrix": breakeven_matrix,
    }


def main() -> None:
    financials = load_and_analyze_financials()
    pricing = analyze_sku_pricing()
    ue = build_unit_economics_model()
    shares = pd.read_csv(DATA_DIR / "track_market_share_benchmarks.csv").to_dict(orient="records")

    summary = {
        "financials": financials,
        "market_shares": shares,
        "sku_pricing": pricing,
        "unit_economics": ue,
    }

    with open(OUT_DIR / "verified_metrics_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("=== 中国无糖茶与中式养生水商业分析模型计算完成 ===")
    nf = financials["nongfu_trajectory"]
    print(f"农夫山泉茶饮营收(亿): 2023={nf['tea_rev_bn'][0]} -> 2024={nf['tea_rev_bn'][1]} -> 2025={nf['tea_rev_bn'][2]}")
    print(f"农夫山泉茶饮占比(%):  2023={nf['tea_share_pct'][0]}% -> 2024={nf['tea_share_pct'][1]}% -> 2025={nf['tea_share_pct'][2]}%")
    print(f"东方树叶 900ml vs 500ml 便利店百毫升单价降幅: {pricing['df_500_vs_900_savings_pct']['cvs_list_saving_pct']}%")
    for m in ue["models"]:
        print(
            f"[{m['model_name']}] 零售价={m['retail_price']} | 出厂净收={m['ex_factory_net']} | "
            f"出厂毛利率={m['gross_margin_pct']}% | 单瓶营业利润={m['operating_profit']}元"
        )
    print(f"汇总文件已输出至: {OUT_DIR / 'verified_metrics_summary.json'}")


if __name__ == "__main__":
    main()
