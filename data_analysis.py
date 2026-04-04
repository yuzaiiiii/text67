import pandas as pd
import matplotlib.pyplot as plt
from io import StringIO

data = '''日期,产品类别,销售额,销量,成本
2025-01-01,电子产品,12500,25,7500
2025-01-02,服装鞋帽,8300,41,4980
2025-01-03,食品饮料,5200,130,2600
2025-01-04,电子产品,15600,31,9400
2025-01-05,家居用品,7100,22,3550
2025-01-06,服装鞋帽,9400,47,5640
2025-01-07,食品饮料,6100,152,3050
2025-01-08,电子产品,14200,28,8500'''

df = pd.read_csv(StringIO(data))

print("=" * 50)
print("1. 数据读取与基本信息")
print("=" * 50)
print(f"数据形状: {df.shape}")
print("\n数据前5行:")
print(df.head())
print("\n数据类型:")
print(df.dtypes)

print("\n" + "=" * 50)
print("2. 数据清洗")
print("=" * 50)
print(f"缺失值数量: {df.isnull().sum().sum()}")
print(f"重复值数量: {df.duplicated().sum()}")

print("\n" + "=" * 50)
print("3. 核心统计分析")
print("=" * 50)
print("\n各产品类别汇总统计:")
category_summary = df.groupby('产品类别').agg({
    '销售额': ['sum', 'mean', 'max', 'min'],
    '销量': ['sum', 'mean', 'max', 'min'],
    '成本': ['sum', 'mean', 'max', 'min']
}).round(2)
print(category_summary)

print("\n整体数据统计:")
print(df[['销售额', '销量', '成本']].describe().round(2))

print("\n销售额与销量的相关性:")
correlation = df['销售额'].corr(df['销量'])
print(f"相关系数: {correlation:.4f}")

df['利润'] = df['销售额'] - df['成本']
print("\n各产品类别总利润:")
profit_summary = df.groupby('产品类别')['利润'].sum().sort_values(ascending=False)
print(profit_summary)

print("\n" + "=" * 50)
print("4. 可视化展示")
print("=" * 50)

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

category_sales = df.groupby('产品类别')['销售额'].sum()
axes[0, 0].bar(category_sales.index, category_sales.values, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'])
axes[0, 0].set_title('各产品类别总销售额', fontsize=14, fontweight='bold')
axes[0, 0].set_xlabel('产品类别', fontsize=12)
axes[0, 0].set_ylabel('销售额(元)', fontsize=12)
axes[0, 0].tick_params(axis='x', rotation=45)
for i, v in enumerate(category_sales.values):
    axes[0, 0].text(i, v + 500, f'{v}', ha='center', fontsize=10)

axes[0, 1].scatter(df['销量'], df['销售额'], c='#FF6B6B', s=100, alpha=0.7, edgecolors='black')
axes[0, 1].set_title('销量与销售额关系散点图', fontsize=14, fontweight='bold')
axes[0, 1].set_xlabel('销量', fontsize=12)
axes[0, 1].set_ylabel('销售额(元)', fontsize=12)
axes[0, 1].grid(True, linestyle='--', alpha=0.7)

category_profit = df.groupby('产品类别')['利润'].sum()
axes[1, 0].pie(category_profit.values, labels=category_profit.index, autopct='%1.1f%%', 
               colors=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4'], startangle=90)
axes[1, 0].set_title('各产品类别利润占比', fontsize=14, fontweight='bold')

daily_sales = df.groupby('日期')['销售额'].sum()
axes[1, 1].plot(daily_sales.index, daily_sales.values, marker='o', linewidth=2, color='#45B7D1', markersize=8)
axes[1, 1].set_title('每日销售额趋势', fontsize=14, fontweight='bold')
axes[1, 1].set_xlabel('日期', fontsize=12)
axes[1, 1].set_ylabel('销售额(元)', fontsize=12)
axes[1, 1].tick_params(axis='x', rotation=45)
axes[1, 1].grid(True, linestyle='--', alpha=0.7)

plt.tight_layout()
plt.savefig('数据分析结果.png', dpi=300, bbox_inches='tight')
print("\n图表已保存为: 数据分析结果.png")

print("\n" + "=" * 50)
print("5. 关键结论")
print("=" * 50)
print(f"1. 销售额最高的产品类别: {category_sales.idxmax()} ({category_sales.max()}元)")
print(f"2. 利润最高的产品类别: {profit_summary.idxmax()} ({profit_summary.max()}元)")
print(f"3. 销售额与销量呈{'正' if correlation > 0 else '负'}相关关系，相关系数为{correlation:.4f}")
print(f"4. 每日销售额均值: {df['销售额'].mean():.2f}元")
print(f"5. 总销售额: {df['销售额'].sum()}元，总利润: {df['利润'].sum()}元")

plt.show()
