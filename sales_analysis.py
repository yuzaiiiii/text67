"""
销售数据全流程分析
数据读取 → 数据清洗 → 核心分析 → 可视化展示 → 结果输出
技术栈: pandas + matplotlib
"""

import io
import sys
import os

# 解决 Windows 控制台 GBK 编码问题
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    import io as _io
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import pandas as pd
import matplotlib
matplotlib.use("Agg")  # 非交互后端，直接保存文件
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# ============================================================
# 解决中文显示：自动检测系统中可用的中文字体
# ============================================================
def setup_chinese_font():
    """按优先级尝试常见中文字体，找到可用的就设置"""
    candidates = [
        "SimHei", "Microsoft YaHei", "WenQuanYi Micro Hei",
        "Noto Sans CJK SC", "PingFang SC", "Heiti SC",
        "AR PL UMing CN", "AR PL UKai CN",
    ]
    available = {f.name for f in fm.fontManager.ttflist}
    for name in candidates:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name, "DejaVu Sans"]
            plt.rcParams["axes.unicode_minus"] = False
            print(f"[字体] 使用: {name}")
            return
    # 全部找不到，回退到 DejaVu Sans（中文显示为方块，但不崩溃）
    print("[字体] 警告: 未找到中文字体，图表中文可能显示为方块")
    print("[字体] 提示: 安装 SimHei 或 WenQuanYi Micro Hei 可解决")
    plt.rcParams["axes.unicode_minus"] = False

setup_chinese_font()

# ============================================================
# 1. 数据读取（内嵌 CSV，模拟从文件加载）
# ============================================================
print("=" * 60)
print("  销售数据分析系统  —— 全流程演示")
print("=" * 60)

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

df = pd.read_csv(io.StringIO(raw_csv))
print(f"\n[1/5] 数据读取完成，共 {len(df)} 条记录，{len(df.columns)} 个字段")
print(f"      字段列表: {list(df.columns)}")

# ============================================================
# 2. 数据清洗
# ============================================================
print("\n" + "-" * 40)
print("[2/5] 数据清洗")

# 类型转换
df["日期"] = pd.to_datetime(df["日期"])
df["销售额"] = pd.to_numeric(df["销售额"], errors="coerce")
df["销量"] = pd.to_numeric(df["销量"], errors="coerce")
df["成本"] = pd.to_numeric(df["成本"], errors="coerce")

# 缺失值检查
missing = df.isnull().sum()
total_missing = missing.sum()
print(f"      缺失值总数: {total_missing}")
if total_missing > 0:
    print(f"      各字段缺失:\n{missing[missing > 0]}")
    df.dropna(inplace=True)
    print(f"      已删除含缺失值的行，剩余 {len(df)} 条")

# 新增分析字段：利润、利润率
df["利润"] = df["销售额"] - df["成本"]
df["利润率"] = (df["利润"] / df["销售额"] * 100).round(2)

print(f"      数据类型已转换，新增字段: 利润, 利润率")
print(f"      日期范围: {df['日期'].min().date()} ~ {df['日期'].max().date()}")

# ============================================================
# 3. 核心分析
# ============================================================
print("\n" + "-" * 40)
print("[3/5] 核心统计分析")

# --- 3.1 总体统计 ---
print("\n  ▶ 总体统计")
for col in ["销售额", "销量", "成本", "利润"]:
    s = df[col]
    print(f"    {col:>4s}: 均值={s.mean():>10.2f}  "
          f"最小={s.min():>10.2f}  最大={s.max():>10.2f}  "
          f"合计={s.sum():>10.2f}")

# --- 3.2 按产品类别分组统计 ---
print("\n  ▶ 按产品类别分组")
group_cat = df.groupby("产品类别").agg(
    总销售额=("销售额", "sum"),
    总销量=("销量", "sum"),
    总成本=("成本", "sum"),
    总利润=("利润", "sum"),
    平均利润率=("利润率", "mean"),
    记录数=("销售额", "count"),
).sort_values("总销售额", ascending=False)
group_cat["平均利润率"] = group_cat["平均利润率"].round(2)
print(group_cat.to_string())

# --- 3.3 日趋势分析 ---
print("\n  ▶ 每日销售额趋势")
daily = df.groupby("日期").agg(
    日销售额=("销售额", "sum"),
    日销量=("销量", "sum"),
    日利润=("利润", "sum"),
).reset_index()
for _, row in daily.iterrows():
    print(f"    {row['日期'].date()}  "
          f"销售额={row['日销售额']:>8.0f}  "
          f"销量={row['日销量']:>5.0f}  "
          f"利润={row['日利润']:>8.0f}")

# --- 3.4 相关性分析 ---
print("\n  ▶ 相关性分析 (Pearson)")
corr_cols = ["销售额", "销量", "成本", "利润"]
corr_matrix = df[corr_cols].corr().round(4)
print(corr_matrix.to_string())

# 提取关键相关性
key_pairs = [
    ("销售额", "成本"), ("销售额", "利润"), ("销量", "销售额"),
]
# 保存销售额与成本的相关性描述，供结论部分使用
r_sales_cost = corr_matrix.loc["销售额", "成本"]
if abs(r_sales_cost) > 0.7:
    sc_strength = "强"
elif abs(r_sales_cost) > 0.4:
    sc_strength = "中等"
else:
    sc_strength = "弱"
sc_direction = "正" if r_sales_cost > 0 else "负"

print("\n  关键相关性:")
for a, b in key_pairs:
    r = corr_matrix.loc[a, b]
    strength = "强" if abs(r) > 0.7 else "中等" if abs(r) > 0.4 else "弱"
    direction = "正" if r > 0 else "负"
    print(f"    {a} ↔ {b}: r={r:+.4f} ({strength}{direction}相关)")

# --- 3.5 利润率排名 ---
print("\n  ▶ 各产品平均利润率排名")
profit_rank = df.groupby("产品类别")["利润率"].mean().sort_values(ascending=False)
for rank, (cat, rate) in enumerate(profit_rank.items(), 1):
    bar = "█" * int(rate / 2)
    print(f"    {rank}. {cat:<6s}  {rate:>6.2f}%  {bar}")

# ============================================================
# 4. 可视化展示（4 张图表：柱状图 + 折线图 + 饼图 + 散点图）
# ============================================================
print("\n" + "-" * 40)
print("[4/5] 生成可视化图表")

output_dir = os.path.dirname(os.path.abspath(__file__))
fig, axes = plt.subplots(2, 2, figsize=(14, 11))
fig.suptitle("2025年1月 销售数据综合分析", fontsize=16, fontweight="bold", y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.95], h_pad=3, w_pad=2)

# 颜色方案
colors_cat = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3"]

# ------ 图1: 各产品类别销售额柱状图 ------
ax1 = axes[0, 0]
cats = group_cat.index.tolist()
vals_sales = group_cat["总销售额"].tolist()
vals_profit = group_cat["总利润"].tolist()

x = range(len(cats))
bar_w = 0.35
bars1 = ax1.bar([i - bar_w / 2 for i in x], vals_sales, bar_w,
                label="销售额", color="#4C72B0", edgecolor="white")
bars2 = ax1.bar([i + bar_w / 2 for i in x], vals_profit, bar_w,
                label="利润", color="#55A868", edgecolor="white")

# 柱顶数值标注
for bar in bars1:
    ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 200,
             f"{bar.get_height():,.0f}", ha="center", va="bottom", fontsize=8)
for bar in bars2:
    ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 200,
             f"{bar.get_height():,.0f}", ha="center", va="bottom", fontsize=8)

ax1.set_title("各产品类别 销售额与利润 对比", fontsize=13, fontweight="bold")
ax1.set_xlabel("产品类别")
ax1.set_ylabel("金额（元）")
ax1.set_xticks(list(x))
ax1.set_xticklabels(cats)
ax1.legend()
ax1.grid(axis="y", alpha=0.3)

# ------ 图2: 每日销售额与销量折线图（双Y轴）------
ax2 = axes[0, 1]
dates_str = [d.strftime("%m-%d") for d in daily["日期"]]
color_line1 = "#4C72B0"
color_line2 = "#DD8452"

line1, = ax2.plot(dates_str, daily["日销售额"], "o-", color=color_line1,
                  linewidth=2, markersize=6, label="日销售额")
ax2.set_xlabel("日期")
ax2.set_ylabel("销售额（元）", color=color_line1)
ax2.tick_params(axis="y", labelcolor=color_line1)

ax2_twin = ax2.twinx()
line2, = ax2_twin.plot(dates_str, daily["日销量"], "s--", color=color_line2,
                       linewidth=2, markersize=6, label="日销量")
ax2_twin.set_ylabel("销量（件）", color=color_line2)
ax2_twin.tick_params(axis="y", labelcolor=color_line2)

# 合并图例
lines = [line1, line2]
labels = [l.get_label() for l in lines]
ax2.legend(lines, labels, loc="upper left")
ax2.set_title("每日销售额与销量趋势", fontsize=13, fontweight="bold")
ax2.grid(axis="y", alpha=0.3)
ax2.tick_params(axis="x", rotation=30)

# ------ 图3: 销售额占比饼图 ------
ax3 = axes[1, 0]
wedges, texts, autotexts = ax3.pie(
    vals_sales, labels=cats, autopct="%1.1f%%",
    colors=colors_cat[:len(cats)], startangle=90,
    pctdistance=0.75, wedgeprops=dict(edgecolor="white", linewidth=2),
)
for t in autotexts:
    t.set_fontsize(10)
    t.set_fontweight("bold")
ax3.set_title("各产品类别 销售额占比", fontsize=13, fontweight="bold")

# ------ 图4: 销售额 vs 成本 散点图 + 利润率着色 ------
ax4 = axes[1, 1]
scatter = ax4.scatter(
    df["成本"], df["销售额"],
    c=df["利润率"], cmap="RdYlGn", s=120, edgecolors="gray", linewidth=0.5,
    alpha=0.85,
)
# 标注每个点的产品类别
for i, row in df.iterrows():
    ax4.annotate(
        row["产品类别"],
        (row["成本"], row["销售额"]),
        textcoords="offset points", xytext=(6, 6),
        fontsize=8, alpha=0.8,
    )

cbar = plt.colorbar(scatter, ax=ax4, shrink=0.8, pad=0.02)
cbar.set_label("利润率 (%)", fontsize=10)

# 添加趋势线
try:
    import numpy as np
    z = np.polyfit(df["成本"], df["销售额"], 1)
    p = np.poly1d(z)
    x_range = np.linspace(df["成本"].min(), df["成本"].max(), 100)
    ax4.plot(x_range, p(x_range), "--", color="gray", alpha=0.6,
             linewidth=1.5, label=f"趋势线 (y={z[0]:.2f}x{z[1]:+.0f})")
    ax4.legend(fontsize=9)
except Exception:
    pass

r_sc = corr_matrix.loc["销售额", "成本"]
ax4.set_title(f"销售额 vs 成本（r={r_sc:+.3f}）", fontsize=13, fontweight="bold")
ax4.set_xlabel("成本（元）")
ax4.set_ylabel("销售额（元）")
ax4.grid(alpha=0.3)

# 保存图表
chart_path = os.path.join(output_dir, "sales_analysis_charts.png")
fig.savefig(chart_path, dpi=150, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"      图表已保存: {chart_path}")

# ============================================================
# 5. 结果输出 —— 核心结论汇总
# ============================================================
print("\n" + "=" * 60)
print("[5/5] 分析结论汇总")
print("=" * 60)

best_cat = group_cat["总销售额"].idxmax()
worst_cat = group_cat["总销售额"].idxmin()
best_profit_cat = group_cat["平均利润率"].idxmax()
max_sales_row = df.loc[df["销售额"].idxmax()]
best_day = daily.loc[daily["日销售额"].idxmax()]

print(f"""
  1. 销售冠军: {best_cat}，总销售额 {group_cat.loc[best_cat, '总销售额']:,.0f} 元
  2. 销售最低: {worst_cat}，总销售额 {group_cat.loc[worst_cat, '总销售额']:,.0f} 元
  3. 利润率最高: {best_profit_cat}，平均利润率 {group_cat.loc[best_profit_cat, '平均利润率']:.2f}%
  4. 单日最高销售: {max_sales_row['日期'].date()} ({max_sales_row['产品类别']})，
     销售额 {max_sales_row['销售额']:,.0f} 元
  5. 日均销售额: {daily['日销售额'].mean():,.0f} 元
  6. 销售额与成本呈{sc_strength}{sc_direction}相关 (r={r_sc:+.4f})，
     说明成本投入对销售额有较强的解释力
  7. 总销售额: {df['销售额'].sum():,.0f} 元
     总利润: {df['利润'].sum():,.0f} 元
     整体利润率: {df['利润'].sum() / df['销售额'].sum() * 100:.2f}%
""")
print("=" * 60)
print("分析完成！")
