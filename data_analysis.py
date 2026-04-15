import matplotlib
matplotlib.use('Agg')
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import sys

data = """日期,产品类别,销售额,销量,成本
2025-01-01,电子产品,12500,25,7500
2025-01-02,服装鞋帽,8300,41,4980
2025-01-03,食品饮料,5200,130,2600
2025-01-04,电子产品,15600,31,9400
2025-01-05,家居用品,7100,22,3550
2025-01-06,服装鞋帽,9400,47,5640
2025-01-07,食品饮料,6100,152,3050
2025-01-08,电子产品,14200,28,8500"""

print("=" * 60)
print("数据分析全流程")
print("=" * 60)

print("\n【第1步】数据读取")
print("-" * 60)
from io import StringIO
df = pd.read_csv(StringIO(data))
print(f"数据行数: {len(df)}, 列数: {len(df.columns)}")
print("\n数据前5行:")
print(df.head())

print("\n【第2步】数据清洗")
print("-" * 60)
df['日期'] = pd.to_datetime(df['日期'])
df['利润'] = df['销售额'] - df['成本']
print(f"缺失值数量:\n{df.isnull().sum()}")
print(f"\n重复行数量: {df.duplicated().sum()}")
print("\n清洗后的数据类型:")
print(df.dtypes)

print("\n【第3步】核心分析")
print("-" * 60)
print("\n=== 基础统计信息 ===")
print(df.describe())

print("\n=== 各产品类别汇总分析 ===")
category_analysis = df.groupby('产品类别').agg({
    '销售额': ['sum', 'mean', 'max', 'min'],
    '销量': ['sum', 'mean', 'max', 'min'],
    '成本': ['sum', 'mean'],
    '利润': ['sum', 'mean']
}).round(2)
print(category_analysis)

print("\n=== 相关性分析 ===")
correlation_matrix = df[['销售额', '销量', '成本', '利润']].corr().round(4)
print(correlation_matrix)

print("\n=== 销售趋势分析 ===")
daily_sales = df.groupby('日期')['销售额'].sum()
print(f"日期范围: {df['日期'].min().strftime('%Y-%m-%d')} 至 {df['日期'].max().strftime('%Y-%m-%d')}")
print(f"总销售额: {df['销售额'].sum():,.0f}")
print(f"总销量: {df['销量'].sum()}")
print(f"总利润: {df['利润'].sum():,.0f}")
print(f"平均单价: {df['销售额'].sum() / df['销量'].sum():.2f}")

top_category = df.groupby('产品类别')['销售额'].sum().idxmax()
top_category_sales = df.groupby('产品类别')['销售额'].sum().max()
print(f"\n销售额最高的产品类别: {top_category} ({top_category_sales:,.0f})")

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

print("\n【第4步】可视化展示")
print("-" * 60)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('销售数据分析报告', fontsize=16, fontweight='bold', y=0.995)

ax1 = axes[0, 0]
category_sales = df.groupby('产品类别')['销售额'].sum().sort_values(ascending=False)
colors = ['#4A90E2', '#50C878', '#FF6B6B', '#FFD93D']
bars = ax1.bar(category_sales.index, category_sales.values, color=colors, edgecolor='black', alpha=0.8)

for bar in bars:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             f'{height:,.0f}',
             ha='center', va='bottom', fontsize=10, fontweight='bold')

ax1.set_title('各产品类别销售额对比', fontsize=12, fontweight='bold')
ax1.set_xlabel('产品类别', fontsize=10)
ax1.set_ylabel('销售额 (元)', fontsize=10)
ax1.grid(axis='y', alpha=0.3)
ax1.set_axisbelow(True)

ax2 = axes[0, 1]
ax2.plot(df['日期'], df['销售额'], marker='o', linewidth=2, color='#4A90E2', 
         markerfacecolor='white', markeredgewidth=2, markersize=8, label='销售额')
ax2.fill_between(df['日期'], df['销售额'], alpha=0.2, color='#4A90E2')

ax2_twin = ax2.twinx()
ax2_twin.plot(df['日期'], df['利润'], marker='s', linewidth=2, color='#FF6B6B',
              markerfacecolor='white', markeredgewidth=2, markersize=6, label='利润', linestyle='--')

ax2.set_title('销售额与利润趋势', fontsize=12, fontweight='bold')
ax2.set_xlabel('日期', fontsize=10)
ax2.set_ylabel('销售额 (元)', fontsize=10, color='#4A90E2')
ax2_twin.set_ylabel('利润 (元)', fontsize=10, color='#FF6B6B')
ax2.tick_params(axis='y', labelcolor='#4A90E2')
ax2_twin.tick_params(axis='y', labelcolor='#FF6B6B')

lines1, labels1 = ax2.get_legend_handles_labels()
lines2, labels2 = ax2_twin.get_legend_handles_labels()
ax2.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
ax2.grid(alpha=0.3)

ax3 = axes[1, 0]
category_volume = df.groupby('产品类别')['销量'].sum()
colors_pie = ['#4A90E2', '#50C878', '#FF6B6B', '#FFD93D']
explode = [0.05 if x == category_volume.idxmax() else 0 for x in category_volume.index]

wedges, texts, autotexts = ax3.pie(category_volume.values, labels=category_volume.index, autopct='%1.1f%%',
                                     startangle=90, colors=colors_pie, explode=explode,
                                     textprops={'fontsize': 10},
                                     wedgeprops={'edgecolor': 'white', 'linewidth': 2})

for autotext in autotexts:
    autotext.set_fontsize(10)
    autotext.set_fontweight('bold')
    autotext.set_color('white')

ax3.set_title('各产品类别销量占比', fontsize=12, fontweight='bold')
ax3.axis('equal')

ax4 = axes[1, 1]
scatter = ax4.scatter(df['销量'], df['销售额'], c=df['利润'], 
                      cmap='RdYlGn', s=150, alpha=0.7, edgecolor='black', linewidth=1.5)

for i, txt in enumerate(df['产品类别']):
    ax4.annotate(txt, (df['销量'].iloc[i], df['销售额'].iloc[i]),
                 fontsize=8, ha='left', va='bottom')

cbar = plt.colorbar(scatter, ax=ax4)
cbar.set_label('利润 (元)', fontsize=10)

ax4.set_title('销量与销售额相关性分析', fontsize=12, fontweight='bold')
ax4.set_xlabel('销量 (件)', fontsize=10)
ax4.set_ylabel('销售额 (元)', fontsize=10)
ax4.grid(alpha=0.3, linestyle='--')

plt.tight_layout(rect=[0, 0, 1, 0.96])

print("\n【第5步】结果输出")
print("-" * 60)
print("\n=== 核心分析结论 ===")
print(f"1. 数据覆盖期间: {df['日期'].min().strftime('%Y-%m-%d')} 至 {df['日期'].max().strftime('%Y-%m-%d')}")
print(f"2. 总销售额: {df['销售额'].sum():,.0f} 元")
print(f"3. 总销量: {df['销量'].sum()} 件")
print(f"4. 总利润: {df['利润'].sum():,.0f} 元")
print(f"5. 平均毛利率: {(df['利润'].sum() / df['销售额'].sum() * 100):.2f}%")

print(f"\n6. 销售额最高的类别: {top_category} ({top_category_sales:,.0f}元)")
print(f"7. 销量最高的类别: {category_volume.idxmax()} ({category_volume.max()}件)")
print(f"8. 利润率最高的类别: {(df.groupby('产品类别').apply(lambda x: (x['利润'].sum()/x['销售额'].sum()*100)).round(2)).idxmax()} ({(df.groupby('产品类别').apply(lambda x: (x['利润'].sum()/x['销售额'].sum()*100)).round(2)).max()}%)")

print("\n=== 相关性分析结论 ===")
sales_vol_corr = correlation_matrix.loc['销售额', '销量']
sales_profit_corr = correlation_matrix.loc['销售额', '利润']
print(f"- 销售额与销量的相关系数: {sales_vol_corr:.4f} (相关性: {'强正相关' if sales_vol_corr > 0.7 else '中等正相关' if sales_vol_corr > 0.3 else '弱相关'})")
print(f"- 销售额与利润的相关系数: {sales_profit_corr:.4f} (相关性: {'强正相关' if sales_profit_corr > 0.7 else '中等正相关' if sales_profit_corr > 0.3 else '弱相关'})")

output_file = '销售数据分析报告.png'
plt.savefig(output_file, dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print(f"\n图表已保存至: {output_file}")

print("\n" + "=" * 60)
print("数据分析完成!")
print("=" * 60)
