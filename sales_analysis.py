# -*- coding: utf-8 -*-
"""销售数据全流程分析：数据读取 → 数据清洗 → 核心分析 → 可视化展示 → 结果输出"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from io import StringIO

matplotlib.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS"]
matplotlib.rcParams["axes.unicode_minus"] = False

# ============================================================
# 1. 数据读取
# ============================================================
raw_csv = """\
日期,产品类别,销售额,销量,成本
2025-01-01,电子产品,12500,25,7500
2025-01-02,服装鞋帽,8300,41,4980
2025-01-03,食品饮料,5200,130,2600
2025-01-04,电子产品,15600,31,9400
2025-01-05,家居用品,7100,22,3550
2025-01-06,服装鞋帽,9400,47,5640
2025-01-07,食品饮料,6100,152,3050
2025-01-08,电子产品,14200,28,8500
"""

df = pd.read_csv(StringIO(raw_csv), parse_dates=["日期"])
print("=" * 60)
print("【步骤1】原始数据概览")
print("=" * 60)
print(df.to_string(index=False))
print(f"\n数据维度: {df.shape[0]} 行 × {df.shape[1]} 列")

# ============================================================
# 2. 数据清洗
# ============================================================
print("\n" + "=" * 60)
print("【步骤2】数据清洗")
print("=" * 60)

print(f"缺失值统计:\n{df.isnull().sum().to_string()}")
print(f"重复行数: {df.duplicated().sum()}")

df.dropna(inplace=True)
df.drop_duplicates(inplace=True)

df["利润"] = df["销售额"] - df["成本"]
df["利润率(%)"] = (df["利润"] / df["销售额"] * 100).round(2)
df["客单价"] = (df["销售额"] / df["销量"]).round(2)

print("\n清洗并派生新列后的数据:")
print(df.to_string(index=False))

# ============================================================
# 3. 核心分析
# ============================================================
print("\n" + "=" * 60)
print("【步骤3】核心统计分析")
print("=" * 60)

# 3.1 整体统计
print("\n>>> 整体指标 <<<")
for col in ["销售额", "销量", "利润"]:
    print(f"  {col} — 均值: {df[col].mean():,.1f}  最大值: {df[col].max():,.1f}  最小值: {df[col].min():,.1f}  总计: {df[col].sum():,.1f}")

# 3.2 按类别汇总
cat_summary = df.groupby("产品类别").agg(
    销售额合计=("销售额", "sum"),
    销量合计=("销量", "sum"),
    利润合计=("利润", "sum"),
    平均利润率=("利润率(%)", "mean"),
    平均客单价=("客单价", "mean"),
).round(2)

print("\n>>> 各产品类别汇总 <<<")
print(cat_summary.to_string())

# 3.3 相关性
print("\n>>> 销售额与销量的相关系数 <<<")
corr = df["销售额"].corr(df["销量"])
print(f"  Pearson 相关系数: {corr:.4f}")
if abs(corr) < 0.3:
    print("  解读: 销售额与销量之间呈弱相关，说明高销量产品未必带来高销售额（单价差异较大）")
elif abs(corr) < 0.7:
    print("  解读: 销售额与销量之间呈中等相关")
else:
    print("  解读: 销售额与销量之间呈强相关")

print("\n>>> 销售额与成本的相关系数 <<<")
corr2 = df["销售额"].corr(df["成本"])
print(f"  Pearson 相关系数: {corr2:.4f}")

# ============================================================
# 4. 可视化展示（3 张图表）
# ============================================================
fig, axes = plt.subplots(1, 3, figsize=(18, 5.5))
fig.suptitle("销售数据综合分析看板", fontsize=16, fontweight="bold", y=1.02)

colors = ["#4C72B0", "#DD8452", "#55A868", "#C44E52"]

# 图1: 柱状图 — 各产品类别销售额与利润对比
ax1 = axes[0]
x_labels = cat_summary.index.tolist()
x_pos = range(len(x_labels))
bar_w = 0.35
bars1 = ax1.bar([p - bar_w / 2 for p in x_pos], cat_summary["销售额合计"], bar_w, label="销售额", color=colors[0])
bars2 = ax1.bar([p + bar_w / 2 for p in x_pos], cat_summary["利润合计"], bar_w, label="利润", color=colors[1])
ax1.set_xticks(list(x_pos))
ax1.set_xticklabels(x_labels, fontsize=9)
ax1.set_ylabel("金额 (元)")
ax1.set_title("各产品类别销售额与利润对比")
ax1.legend()
ax1.bar_label(bars1, fmt="{:,.0f}", fontsize=7, padding=2)
ax1.bar_label(bars2, fmt="{:,.0f}", fontsize=7, padding=2)

# 图2: 饼图 — 各类别销量占比
ax2 = axes[1]
ax2.pie(
    cat_summary["销量合计"],
    labels=x_labels,
    autopct="%1.1f%%",
    colors=colors[: len(x_labels)],
    startangle=90,
    wedgeprops={"edgecolor": "white", "linewidth": 1.2},
)
ax2.set_title("各产品类别销量占比")

# 图3: 散点图 — 销售额 vs 销量（按类别着色）
ax3 = axes[2]
categories = df["产品类别"].unique()
for i, cat in enumerate(categories):
    subset = df[df["产品类别"] == cat]
    ax3.scatter(subset["销量"], subset["销售额"], label=cat, color=colors[i % len(colors)], s=80, edgecolors="white", linewidth=0.8)
ax3.set_xlabel("销量 (件)")
ax3.set_ylabel("销售额 (元)")
ax3.set_title("销售额与销量关系散点图")
ax3.legend(fontsize=8)

plt.tight_layout()
plt.savefig("sales_analysis_charts.png", dpi=150, bbox_inches="tight")
print("\n" + "=" * 60)
print("【步骤4】图表已保存至 sales_analysis_charts.png")
print("=" * 60)
plt.show()

# ============================================================
# 5. 结果输出 — 数据结论
# ============================================================
best_cat = cat_summary["销售额合计"].idxmax()
best_profit_cat = cat_summary["平均利润率"].idxmax()
highest_unit_price_cat = cat_summary["平均客单价"].idxmax()

print("\n" + "=" * 60)
print("【步骤5】数据结论")
print("=" * 60)
print(f"  1. 销售额最高的品类: {best_cat}，合计 {cat_summary.loc[best_cat, '销售额合计']:,.0f} 元")
print(f"  2. 平均利润率最高的品类: {best_profit_cat}，利润率 {cat_summary.loc[best_profit_cat, '平均利润率']:.2f}%")
print(f"  3. 平均客单价最高的品类: {highest_unit_price_cat}，客单价 {cat_summary.loc[highest_unit_price_cat, '平均客单价']:.2f} 元")
print(f"  4. 销售额与销量相关系数仅为 {corr:.2f}，表明高销量品类（如食品饮料）单价低，")
print(f"     而高客单价品类（如电子产品）销量较少，两者贡献模式截然不同")
print(f"  5. 销售额与成本高度相关（r={corr2:.2f}），成本管控是提升利润率的关键")
print(f"\n全流程分析完成。")
