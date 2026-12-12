"""
消费者评论/社媒文本多维度洞察编码工具（可插拔复用脚本）
用途：
- 面向电商（京东/天猫）或小红书公开评论 CSV，自动执行【消费场景 / 购买驱动 / 复购痛点 / 情感倾向】定量编码；
- 支持一键输出各品牌维度的提及率矩阵与口碑对比表，用于品牌健康度跟踪与新品概念验证。

使用方式：
    python src/03_review_aspect_analyzer.py --input data/your_reviews.csv --output outputs/review_insights.csv
输入 CSV 需包含列：brand, review_text（可选 rating 列）。
"""

from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd

# 基于魔镜洞察 / 小红书 / 艾媒咨询 2024-2025 行业洞察提炼的标准化词典
TAXONOMY = {
    "场景_职场办公": ["上班", "工位", "办公", "加班", "熬夜", "提神", "续命", "早八", "下午茶"],
    "场景_佐餐解腻": ["解腻", "刮油", "火锅", "烧烤", "外卖", "吃饭", "配餐", "轻食", "油腻"],
    "场景_健身减脂": ["健身", "运动", "减脂", "减肥", "控糖", "消肿", "身材", "热量", "卡路里"],
    "场景_节气轻养生": ["祛湿", "气血", "养生", "滋补", "三伏", "秋冬", "暖胃", "姨妈", "上火"],
    "驱动_0糖洁净配料": ["0糖", "无糖", "零糖", "配料表", "干净", "无添加", "无香精", "健康", "低负担"],
    "驱动_口感茶香还原": ["茶香", "回甘", "清爽", "现泡", "现熬", "好喝", "顺口", "浓郁", "不涩"],
    "驱动_大瓶水替性价比": ["大瓶", "900ml", "1L", "划算", "性价比", "当水喝", "囤货", "整箱"],
    "痛点_寡淡或口味怪": ["淡如水", "寡淡", "没味道", "中药味", "涩口", "苦涩", "难喝", "奇怪", "香精味"],
    "痛点_价格溢价质疑": ["太贵", "智商税", "不值", "溢价", "自己煮", "成本", "涨价", "性价比低"],
    "痛点_功效体感模糊": ["没感觉", "没效果", "心理安慰", "智商税", "玄学"],
}

POS_WORDS = ["好喝", "清爽", "回甘", "回购", "推荐", "喜欢", "干净", "解腻", "划算", "顺口"]
NEG_WORDS = ["难喝", "寡淡", "太贵", "智商税", "苦涩", "中药味", "踩雷", "不回购", "淡如水", "没效果"]


def score_review(text: str) -> dict:
    text_str = str(text)
    flags = {k: int(any(w in text_str for w in words)) for k, words in TAXONOMY.items()}
    pos = sum(1 for w in POS_WORDS if w in text_str)
    neg = sum(1 for w in NEG_WORDS if w in text_str)
    if pos > neg:
        sentiment = "正向"
    elif neg > pos:
        sentiment = "负向"
    else:
        sentiment = "中性"
    flags["sentiment"] = sentiment
    return flags


def analyze_csv(input_path: Path, output_path: Path) -> pd.DataFrame:
    df = pd.read_csv(input_path)
    if not {"brand", "review_text"}.issubset(df.columns):
        raise ValueError("输入 CSV 必须包含 'brand' 和 'review_text' 两列。")

    coded = df["review_text"].apply(score_review).apply(pd.Series)
    merged = pd.concat([df, coded], axis=1)

    aspect_cols = list(TAXONOMY.keys())
    summary = merged.groupby("brand")[aspect_cols].mean().mul(100).round(1)
    summary["样本量"] = merged.groupby("brand").size()
    summary["负向情绪占比(%)"] = (
        merged.groupby("brand")["sentiment"].apply(lambda s: (s == "负向").mean() * 100).round(1)
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(output_path, encoding="utf-8-sig")
    print(f"评论多维度编码汇总已保存至: {output_path}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="无糖茶与中式养生水评论文本多维度洞察编码器")
    parser.add_argument("--input", type=Path, required=True, help="包含 brand, review_text 列的评论 CSV 路径")
    parser.add_argument("--output", type=Path, default=Path("outputs/review_insights_summary.csv"), help="汇总表输出路径")
    args = parser.parse_args()
    analyze_csv(args.input, args.output)


if __name__ == "__main__":
    main()
