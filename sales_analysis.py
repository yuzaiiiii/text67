import sys
import io as _io
sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import io
import numpy as np

matplotlib.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial"]
matplotlib.rcParams["axes.unicode_minus"] = False

# ============================================================
# 1. 数据读取
# ============================================================
raw_csv = """日期,产品类别,销售额,销量,成本
2025-01-01,电子产品,12500,25,7500
2025-01-02,服装鞋帽,8300,41,4980
2025-01-03,食品饮料,5200,130,2600
2025-01-04,电子产品,15600,31,9400
2025-01-05,家居用品,7100,22,3550
2025-01-06,服装鞋帽,9400,47,5640
2025-01-07,食品饮料,6100,152,3050
2025-01-08,电子产品,14200,28,8500"""

df = pd.read_csv(io.StringIO(raw_csv))
print("=" * 60)
print("【1】原始数据（共 {} 条记录）".format(len(df)))
print("=" * 60)
print(df.to_string(index=False))

# ============================================================
# 2. 数据清洗
# ============================================================
df["日期"] = pd.to_datetime(df["日期"])
df["产品类别"] = df["产品类别"].astype(str).str.strip()
numeric_cols = ["销售额", "销量", "成本"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 检查缺失值
missing = df.isnull().sum()
has_missing = missing[missing > 0]
if not has_missing.empty:
    print("\n⚠ 发现缺失值，已填充为均值：")
    for col in has_missing.index:
        fill_val = df[col].mean()
        df[col].fillna(fill_val, inplace=True)
        print(f"  {col}: 填充 {fill_val:.2f}")
else:
    print("\n✔ 数据无缺失值，清洗完成")

# 增加利润列
df["利润"] = df["销售额"] - df["成本"]
df["利润率"] = (df["利润"] / df["销售额"] * 100).round(2)
df["单件售价"] = (df["销售额"] / df["销量"]).round(2)

print("\n清洗后数据（含派生指标）：")
print(df.to_string(index=False))

# ============================================================
# 3. 核心分析
# ============================================================
print("\n" + "=" * 60)
print("【2】核心统计指标")
print("=" * 60)

# 总体统计
overall = df[numeric_cols + ["利润"]].describe().round(2)
print("\n▶ 总体描述统计：")
print(overall.to_string())

# 极值
print(f"\n▶ 最值：")
print(f"  销售额最高：{df['销售额'].max():,.0f}  最低：{df['销售额'].min():,.0f}")
print(f"  利润最高：  {df['利润'].max():,.0f}  最低：{df['利润'].min():,.0f}")
print(f"  销量最高：  {df['销量'].max():,}  最低：{df['销量'].min():,}")

# 相关性
corr = df[numeric_cols + ["利润"]].corr().round(3)
print(f"\n▶ 相关性矩阵：")
print(corr.to_string())

# 按类别汇总
cat_group = df.groupby("产品类别").agg(
    总销售额=("销售额", "sum"),
    总销量=("销量", "sum"),
    总成本=("成本", "sum"),
    总利润=("利润", "sum"),
    平均利润率=("利润率", "mean"),
    平均单件售价=("单件售价", "mean"),
    记录数=("日期", "count"),
).round(2)

print("\n" + "=" * 60)
print("【3】按产品类别汇总")
print("=" * 60)
print(cat_group.to_string())

# 按日期趋势
print("\n" + "=" * 60)
print("【4】日期趋势概览")
print("=" * 60)
date_trend = df.set_index("日期")[["销售额", "销量", "利润"]].sort_index()
print(date_trend.to_string())

# ============================================================
# 4. 可视化
# ============================================================
fig, axes = plt.subplots(1, 3, figsize=(18, 5.5))

# ---- 图1: 各产品类别销售额与利润对比（柱状图） ----
ax1 = axes[0]
categories = cat_group.index.tolist()
x = np.arange(len(categories))
width = 0.35

bars1 = ax1.bar(x - width / 2, cat_group["总销售额"], width, label="总销售额", color="#4E79A7")
bars2 = ax1.bar(x + width / 2, cat_group["总利润"], width, label="总利润", color="#F28E2B")

ax1.set_title("各产品类别：销售额 vs 利润", fontsize=14, weight="bold")
ax1.set_xlabel("产品类别", fontsize=12)
ax1.set_ylabel("金额（元）", fontsize=12)
ax1.set_xticks(x)
ax1.set_xticklabels(categories, fontsize=10)
ax1.legend(fontsize=10, loc="upper left")
ax1.bar_label(bars1, fmt="%,.0f", fontsize=8, padding=3)
ax1.bar_label(bars2, fmt="%,.0f", fontsize=8, padding=3)

# ---- 图2: 日期趋势折线图 ----
ax2 = axes[1]
dates = date_trend.index

ax2.plot(dates, date_trend["销售额"], marker="o", linewidth=2, label="销售额", color="#4E79A7")
ax2.plot(dates, date_trend["利润"], marker="s", linewidth=2, label="利润", color="#F28E2B")

ax2.set_title("销售额与利润日期趋势", fontsize=14, weight="bold")
ax2.set_xlabel("日期", fontsize=12)
ax2.set_ylabel("金额（元）", fontsize=12)
ax2.legend(fontsize=10)
ax2.tick_params(axis="x", rotation=30)
for d, s, p in zip(dates, date_trend["销售额"], date_trend["利润"]):
    ax2.annotate(f"{s:,.0f}", (d, s), textcoords="offset points", xytext=(0, 8), fontsize=7, color="#4E79A7")

# ---- 图3: 各类别利润率与单件售价散点图 ----
ax3 = axes[2]
colors_map = {"电子产品": "#4E79A7", "服装鞋帽": "#F28E2B", "食品饮料": "#59A14F", "家居用品": "#E15759"}
for cat in categories:
    subset = df[df["产品类别"] == cat]
    ax3.scatter(
        subset["利润率"],
        subset["单件售价"],
        s=subset["销量"] * 5,
        label=cat,
        color=colors_map.get(cat, "#999999"),
        alpha=0.7,
        edgecolors="black",
        linewidths=0.5,
    )

ax3.set_title("利润率 vs 单件售价（气泡大小=销量）", fontsize=14, weight="bold")
ax3.set_xlabel("利润率（%）", fontsize=12)
ax3.set_ylabel("单件售价（元）", fontsize=12)
ax3.legend(fontsize=10, loc="upper left")

plt.tight_layout(pad=2.0)
plt.savefig("sales_analysis.png", dpi=150, bbox_inches="tight")
print("\n✔ 图表已保存至 sales_analysis.png")
plt.show()

# ============================================================
# 5. 结论输出
# ============================================================
print("\n" + "=" * 60)
print("【5】数据结论")
print("=" * 60)

best_profit_cat = cat_group["总利润"].idxmax()
best_margin_cat = cat_group["平均利润率"].idxmax()
best_volume_cat = cat_group["总销量"].idxmax()

print(f"  → 利润最高类别：{best_profit_cat}（总利润 {cat_group.loc[best_profit_cat, '总利润']:,.0f} 元）")
print(f"  → 利润率最高类别：{best_margin_cat}（平均利润率 {cat_group.loc[best_margin_cat, '平均利润率']:.2f}%）")
print(f"  → 销量最大类别：{best_volume_cat}（总销量 {cat_group.loc[best_volume_cat, '总销量']:,} 件）")
print(f"  → 销售额与利润相关性：{corr.loc['销售额', '利润']:.3f}（强正相关）")
print(f"  → 销售额与销量相关性：{corr.loc['销售额', '销量']:.3f}")
print(f"  → 总销售额：{df['销售额'].sum():,.0f} 元  总利润：{df['利润'].sum():,.0f} 元  整体利润率：{df['利润'].sum() / df['销售额'].sum() * 100:.2f}%")