import matplotlib.pyplot as plt
import matplotlib
from matplotlib.font_manager import FontProperties
import pandas as pd


def setup_chinese_font():
    """
    设置中文字体，解决中文显示问题
    """
    matplotlib.rcParams['axes.unicode_minus'] = False
    
    try:
        font = FontProperties(fname=r"C:\Windows\Fonts\simhei.ttf", size=12)
        plt.rcParams['font.sans-serif'] = ['SimHei']
        return font
    except:
        try:
            font = FontProperties(fname=r"C:\Windows\Fonts\msyh.ttc", size=12)
            plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
            return font
        except:
            plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']
            return None


def plot_category_sales_bar(df, save_path=None):
    """
    绘制各产品类别销售额柱状图
    :param df: DataFrame
    :param save_path: 保存路径
    """
    print("\n生成产品类别销售额柱状图...")
    
    setup_chinese_font()
    
    # 按产品类别汇总销售额
    category_sales = df.groupby('产品类别')['销售额'].sum().sort_values(ascending=False)
    categories = category_sales.index.tolist()
    sales_values = category_sales.values.tolist()
    
    # 设置颜色
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(categories, sales_values, color=colors[:len(categories)], edgecolor='black', linewidth=1)
    
    # 添加数据标签
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 500,
                f'{int(height):,}',
                ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    ax.set_title('各产品类别销售额对比', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('产品类别', fontsize=12, fontweight='medium')
    ax.set_ylabel('销售额 (元)', fontsize=12, fontweight='medium')
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    ax.set_axisbelow(True)
    
    plt.xticks(rotation=0, fontsize=11)
    plt.yticks(fontsize=11)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"图表已保存至: {save_path}")
    
    plt.show()


def plot_daily_sales_line(df, save_path=None):
    """
    绘制每日销售额趋势折线图
    :param df: DataFrame
    :param save_path: 保存路径
    """
    print("\n生成每日销售额趋势折线图...")
    
    setup_chinese_font()
    
    # 按日期排序
    df_sorted = df.sort_values('日期')
    
    fig, ax1 = plt.subplots(figsize=(12, 6))
    
    # 绘制销售额
    color = '#1f77b4'
    ax1.set_xlabel('日期', fontsize=12, fontweight='medium')
    ax1.set_ylabel('销售额 (元)', fontsize=12, fontweight='medium', color=color)
    line1 = ax1.plot(df_sorted['日期'].dt.strftime('%m-%d'), df_sorted['销售额'], 
                     color=color, marker='o', markersize=8, linewidth=2, label='销售额')
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.grid(axis='y', linestyle='--', alpha=0.7)
    
    # 添加数据标签
    for i, (date, sales) in enumerate(zip(df_sorted['日期'].dt.strftime('%m-%d'), df_sorted['销售额'])):
        ax1.text(i, sales + 500, f'{sales:,}', ha='center', va='bottom', fontsize=9)
    
    # 创建第二个y轴用于销量
    ax2 = ax1.twinx()
    color = '#ff7f0e'
    ax2.set_ylabel('销量 (件)', fontsize=12, fontweight='medium', color=color)
    line2 = ax2.plot(df_sorted['日期'].dt.strftime('%m-%d'), df_sorted['销量'], 
                     color=color, marker='s', markersize=8, linewidth=2, label='销量')
    ax2.tick_params(axis='y', labelcolor=color)
    
    # 添加图例
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper left', fontsize=11)
    
    ax1.set_title('每日销售额与销量趋势', fontsize=16, fontweight='bold', pad=20)
    ax1.set_xticklabels(df_sorted['日期'].dt.strftime('%m-%d'), rotation=0, fontsize=11)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"图表已保存至: {save_path}")
    
    plt.show()


def plot_sales_pie(df, save_path=None):
    """
    绘制各产品类别销售额占比饼图
    :param df: DataFrame
    :param save_path: 保存路径
    """
    print("\n生成产品类别销售额占比饼图...")
    
    setup_chinese_font()
    
    # 按产品类别汇总销售额
    category_sales = df.groupby('产品类别')['销售额'].sum()
    categories = category_sales.index.tolist()
    sales_values = category_sales.values.tolist()
    
    # 计算百分比
    total = sum(sales_values)
    percentages = [v / total * 100 for v in sales_values]
    
    # 设置颜色
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # 绘制饼图
    wedges, texts, autotexts = ax.pie(
        sales_values,
        labels=categories,
        colors=colors[:len(categories)],
        autopct='%1.1f%%',
        startangle=90,
        shadow=False,
        explode=[0.05] * len(categories),
        wedgeprops=dict(edgecolor='white', linewidth=2),
        textprops=dict(fontsize=11, fontweight='medium'),
        pctdistance=0.85
    )
    
    # 设置百分比文本样式
    for autotext in autotexts:
        autotext.set_fontsize(12)
        autotext.set_fontweight('bold')
    
    # 添加中心圆（环形图效果）
    centre_circle = plt.Circle((0, 0), 0.70, fc='white')
    fig.gca().add_artist(centre_circle)
    
    ax.set_title('各产品类别销售额占比分布', fontsize=16, fontweight='bold', pad=20)
    ax.axis('equal')  # 保证饼图是圆形
    
    # 添加图例
    plt.legend(wedges, categories,
               title="产品类别",
               loc="center left",
               bbox_to_anchor=(1, 0, 0.5, 1),
               fontsize=10)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"图表已保存至: {save_path}")
    
    plt.show()


def plot_sales_scatter(df, save_path=None):
    """
    绘制销售额与销量散点图
    :param df: DataFrame
    :param save_path: 保存路径
    """
    print("\n生成销售额与销量关系散点图...")
    
    setup_chinese_font()
    
    # 按产品类别着色
    categories = df['产品类别'].unique()
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    color_map = dict(zip(categories, colors[:len(categories)]))
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # 绘制散点，按产品类别分组
    for category in categories:
        subset = df[df['产品类别'] == category]
        ax.scatter(subset['销量'], subset['销售额'], 
                   s=subset['利润']/50,  # 用利润大小表示点的大小
                   c=color_map[category],
                   label=category,
                   alpha=0.7,
                   edgecolors='black',
                   linewidth=1)
    
    ax.set_title('销售额与销量关系分析 (点大小代表利润)', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('销量 (件)', fontsize=12, fontweight='medium')
    ax.set_ylabel('销售额 (元)', fontsize=12, fontweight='medium')
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(title='产品类别', fontsize=11)
    
    # 添加数据标签
    for i, row in df.iterrows():
        ax.annotate(f"{row['产品类别']}\n{row['日期'].strftime('%m-%d')}",
                    (row['销量'], row['销售额']),
                    textcoords="offset points",
                    xytext=(5, 5),
                    ha='center',
                    fontsize=8,
                    alpha=0.8)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"图表已保存至: {save_path}")
    
    plt.show()


def generate_all_charts(df, save_dir=None):
    """
    生成所有图表
    :param df: DataFrame
    :param save_dir: 保存目录
    """
    print("\n" + "="*60)
    print("可视化图表生成")
    print("="*60)
    
    import os
    
    if save_dir and not os.path.exists(save_dir):
        os.makedirs(save_dir)
    
    # 生成柱状图
    bar_path = os.path.join(save_dir, 'category_sales_bar.png') if save_dir else None
    plot_category_sales_bar(df, bar_path)
    
    # 生成折线图
    line_path = os.path.join(save_dir, 'daily_sales_line.png') if save_dir else None
    plot_daily_sales_line(df, line_path)
    
    # 生成饼图
    pie_path = os.path.join(save_dir, 'sales_pie.png') if save_dir else None
    plot_sales_pie(df, pie_path)
    
    print("\n所有图表生成完成！")