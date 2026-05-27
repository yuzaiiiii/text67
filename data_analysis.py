# -*- coding: utf-8 -*-
"""
数据分析全流程示例脚本
技术栈：pandas（数据分析）+ matplotlib（可视化）
全流程：数据读取 → 数据清洗 → 核心分析 → 可视化展示 → 结果输出
"""

import io
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 非交互后端，无需 GUI 即可运行
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# ==================== 全局字体设置（支持中文显示） ====================
_FONT_CANDIDATES = [
    "SimHei", "Microsoft YaHei", "PingFang SC", "Heiti SC",
    "WenQuanYi Micro Hei", "Noto Sans CJK SC", "AR PL UMing CN",
]
_FALLBACK = "DejaVu Sans"

_available_fonts = {f.name for f in matplotlib.font_manager.fontManager.ttflist}
_chosen_font = next((f for f in _FONT_CANDIDATES if f in _available_fonts), _FALLBACK)

plt.rcParams.update({
    "font.sans-serif": [_chosen_font, _FALLBACK],
    "axes.unicode_minus": False,
    "figure.dpi": 120,
})

# ==================== 1. 数据读取 ====================
RAW_CSV = """\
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

print("=" * 60)
print("  Step 1 / 数据读取")
print("=" * 60)

df = pd.read_csv(io.StringIO(RAW_CSV))
print(f"[OK] 成功读取 {len(df)} 条记录、{len(df.columns)} 个字段")
print(df.head())

# ==================== 2. 数据清洗 ====================
print("\n" + "=" * 60)
print("  Step 2 / 数据清洗")
print("=" * 60)

# 2-1 日期列转 datetime
df["日期"] = pd.to_datetime(df["日期"], errors="coerce")

# 2-2 去除全空行
df.dropna(how="all", inplace=True)

# 2-3 数值列强制转换（防止脏数据）
for col in ["销售额", "销量", "成本"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 2-4 去除关键数值列为空的行
df.dropna(subset=["销售额", "销量", "成本"], inplace=True)

# 2-5 去除重复行
df.drop_duplicates(inplace=True)

# 2-6 按日期排序
df.sort_values("日期", inplace=True)
df.reset_index(drop=True, inplace=True)

# 2-7 派生字段：利润、利润率
df["利润"] = df["销售额"] - df["成本"]
df["利润率"] = (df["利润"] / df["销售额"] * 100).round(2)

print(f"[OK] 清洗完成，剩余 {len(df)} 条有效记录")
print(df.dtypes)
print("\n清洗后数据预览：")
print(df.to_string(index=False))

# ==================== 3. 核心分析 ====================
print("\n" + "=" * 60)
print("  Step 3 / 核心统计分析")
print("=" * 60)

# 3-1 数值列描述统计
numeric_cols = ["销售额", "销量", "成本", "利润", "利润率"]
desc = df[numeric_cols].describe().round(2)
print("\n[描述统计]")
print(desc)

# 3-2 均值 / 最值
print("\n[均值与最值]")
for col in ["销售额", "销量", "成本", "利润"]:
    print(f"  {col: <6s}  均值={df[col].mean():>10,.2f}  "
          f"最小={df[col].min():>10,.2f}  最大={df[col].max():>10,.2f}")

# 3-3 按产品类别分组聚合
cat_agg = df.groupby("产品类别").agg(
    总销售额=("销售额", "sum"),
    总销量=("销量", "sum"),
    总成本=("成本", "sum"),
    总利润=("利润", "sum"),
    平均利润率=("利润率", "mean"),
).sort_values("总销售额", ascending=False)
cat_agg["平均利润率"] = cat_agg["平均利润率"].round(2)

print("\n[按产品类别汇总]")
print(cat_agg.to_string())

# 3-4 相关性分析
corr_cols = ["销售额", "销量", "成本", "利润"]
corr_matrix = df[corr_cols].corr().round(4)
print("\n[相关性矩阵 (Pearson)]")
print(corr_matrix.to_string())

# 3-5 销售冠军 & 利润率冠军
top_sales_row = df.loc[df["销售额"].idxmax()]
top_margin_row = df.loc[df["利润率"].idxmax()]
print(f"\n[销售额冠军] {top_sales_row['日期'].strftime('%Y-%m-%d')} "
      f"{top_sales_row['产品类别']}  销售额={top_sales_row['销售额']:,.0f}")
print(f"[利润率冠军] {top_margin_row['日期'].strftime('%Y-%m-%d')} "
      f"{top_margin_row['产品类别']}  利润率={top_margin_row['利润率']:.2f}%")

# ==================== 4. 可视化展示 ====================
print("\n" + "=" * 60)
print("  Step 4 / 可视化图表生成")
print("=" * 60)

_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3"]
_date_labels = [d.strftime("%m-%d") for d in df["日期"]]

# --------------- Chart 1：各产品类别总销售额（柱状图） ---------------
fig_bar, ax_bar = plt.subplots(figsize=(8, 5))
categories = cat_agg.index.tolist()
bar_vals = cat_agg["总销售额"].values

bars = ax_bar.bar(categories, bar_vals, color=_COLORS[:len(categories)],
                  edgecolor="white", linewidth=0.8)
for bar, val in zip(bars, bar_vals):
    ax_bar.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 150,
                f"{val:,.0f}", ha="center", va="bottom", fontsize=9)

ax_bar.set_title("各产品类别总销售额", fontsize=14, fontweight="bold", pad=12)
ax_bar.set_xlabel("产品类别", fontsize=11)
ax_bar.set_ylabel("总销售额（元）", fontsize=11)
ax_bar.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
ax_bar.spines[["top", "right"]].set_visible(False)
fig_bar.tight_layout()
fig_bar.savefig("chart1_类别销售额_柱状图.png")
print("[CHART 1] 已保存 -> chart1_类别销售额_柱状图.png")
plt.close(fig_bar)

# --------------- Chart 2：每日销售额与利润折线图（双轴） ---------------
fig_line, ax1 = plt.subplots(figsize=(9, 5))

line_sales, = ax1.plot(_date_labels, df["销售额"], marker="o", markersize=5,
                       color="#4C72B0", linewidth=2, label="销售额")
line_profit, = ax1.plot(_date_labels, df["利润"], marker="s", markersize=5,
                        color="#55A868", linewidth=2, label="利润")
line_cost, = ax1.plot(_date_labels, df["成本"], marker="^", markersize=5,
                      color="#C44E52", linewidth=2, linestyle="--", label="成本")

ax1.set_title("每日销售额、利润、成本趋势", fontsize=14, fontweight="bold", pad=12)
ax1.set_xlabel("日期", fontsize=11)
ax1.set_ylabel("金额（元）", fontsize=11)
ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
ax1.legend(handles=[line_sales, line_profit, line_cost], loc="upper left", fontsize=10)
ax1.spines[["top", "right"]].set_visible(False)
ax1.grid(axis="y", linestyle="--", alpha=0.4)
fig_line.tight_layout()
fig_line.savefig("chart2_每日趋势_折线图.png")
print("[CHART 2] 已保存 -> chart2_每日趋势_折线图.png")
plt.close(fig_line)

# --------------- Chart 3：销售额占比（饼图） ---------------
fig_pie, ax_pie = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax_pie.pie(
    cat_agg["总销售额"],
    labels=cat_agg.index,
    autopct=lambda pct: f"{pct:.1f}%",
    colors=_COLORS[:len(cat_agg)],
    startangle=140,
    pctdistance=0.72,
    wedgeprops=dict(width=0.5, edgecolor="white"),
)
for t in autotexts:
    t.set_fontsize(11)
    t.set_fontweight("bold")
for t in texts:
    t.set_fontsize(11)

ax_pie.set_title("各产品类别销售额占比", fontsize=14, fontweight="bold", pad=16)
fig_pie.tight_layout()
fig_pie.savefig("chart3_销售额占比_饼图.png")
print("[CHART 3] 已保存 -> chart3_销售额占比_饼图.png")
plt.close(fig_pie)

# ==================== 5. 结论输出 ====================
print("\n" + "=" * 60)
print("  Step 5 / 分析结论")
print("=" * 60)

top_cat = cat_agg.index[0]
low_cat = cat_agg.index[-1]
avg_margin = df["利润率"].mean()
total_profit = df["利润"].sum()
print(f"""
  1. {top_cat}是销售额最高的品类（{cat_agg.loc[top_cat, "总销售额"]:,.0f} 元），
     {low_cat}销售额最低（{cat_agg.loc[low_cat, "总销售额"]:,.0f} 元）。
  2. 整体平均利润率为 {avg_margin:.2f}%，总利润为 {total_profit:,.0f} 元。
  3. 利润率最高品类为「{cat_agg["平均利润率"].idxmax()}」
     （平均 {cat_agg["平均利润率"].max():.2f}%），盈利效率最优。
  4. 销售额与成本高度正相关（r={corr_matrix.loc["销售额", "成本"]:.4f}），
     说明高销售伴随高成本；销量与销售额相关性
     r={corr_matrix.loc["销售额", "销量"]:.4f}。
""")

print("=" * 60)
print("  全流程分析完成，共生成 3 张图表")
print("=" * 60)
