# -*- coding: utf-8 -*-
"""
可视化模块 - 简化版
"""

import matplotlib.pyplot as plt
import matplotlib
import pandas as pd
import os

# 默认颜色
COLORS = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

# Windows 字体路径
WINDOWS_FONTS = [
    r'C:\Windows\Fonts\simhei.ttf',
    r'C:\Windows\Fonts\msyh.ttc',
    r'C:\Windows\Fonts\simkai.ttf',
]


def setup_chinese_font():
    """设置中文字体"""
    matplotlib.rcParams['axes.unicode_minus'] = False
    
    for font_path in WINDOWS_FONTS:
        try:
            if os.path.exists(font_path):
                from matplotlib.font_manager import FontProperties
                font = FontProperties(fname=font_path, size=12)
                font_name = os.path.basename(font_path).replace('.ttf', '').replace('.ttc', '')
                plt.rcParams['font.sans-serif'] = [font_name]
                return font
        except Exception:
            continue
    
    # 尝试系统默认
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
    return None


def plot_bar(df, category_col='产品类别', value_col='销售额', 
             title='销售额对比', xlabel='产品类别', ylabel='销售额 (元)',
             save_path=None, show=True, figsize=(10, 6)):
    """
    绘制柱状图
    """
    setup_chinese_font()
    
    grouped = df.groupby(category_col)[value_col].sum().sort_values(ascending=True)
    
    fig, ax = plt.subplots(figsize=figsize)
    bars = ax.barh(grouped.index, grouped.values, color=COLORS[:len(grouped)])
    
    for bar in bars:
        width = bar.get_width()
        ax.text(width, bar.get_y() + bar.get_height()/2, 
                f'{width:,}', va='center', ha='left', fontsize=10)
    
    ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel(xlabel, fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"柱状图已保存至: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()
    
    return fig


def plot_line(df, date_col='日期', value_cols=['销售额'], secondary_col=None,
              title='销售趋势', xlabel='日期', ylabel='金额 (元)',
              secondary_ylabel='数量', save_path=None, show=True, figsize=(12, 6)):
    """
    绘制折线图（支持双Y轴）
    """
    setup_chinese_font()
    
    df_sorted = df.sort_values(by=date_col).copy()
    df_sorted[date_col] = df_sorted[date_col].astype(str).str.split(' ').str[0]
    
    fig, ax1 = plt.subplots(figsize=figsize)
    
    for i, col in enumerate(value_cols):
        ax1.plot(df_sorted[date_col], df_sorted[col], 
                 marker='o', linewidth=2, color=COLORS[i], label=col)
        for j, val in enumerate(df_sorted[col]):
            ax1.text(j, val, f'{val:,}', ha='center', va='bottom', fontsize=9)
    
    ax1.set_title(title, fontsize=14, fontweight='bold', pad=15)
    ax1.set_xlabel(xlabel, fontsize=12)
    ax1.set_ylabel(ylabel, fontsize=12)
    ax1.legend(loc='upper left')
    ax1.tick_params(axis='x', rotation=45)
    
    if secondary_col and secondary_col in df.columns:
        ax2 = ax1.twinx()
        ax2.plot(df_sorted[date_col], df_sorted[secondary_col], 
                 marker='s', linewidth=2, color=COLORS[len(value_cols)], label=secondary_col)
        for j, val in enumerate(df_sorted[secondary_col]):
            ax2.text(j, val, f'{val}', ha='center', va='top', fontsize=9)
        ax2.set_ylabel(secondary_ylabel, fontsize=12)
        ax2.legend(loc='upper right')
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"折线图已保存至: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()
    
    return fig


def plot_pie(df, category_col='产品类别', value_col='销售额',
             title='销售额占比', save_path=None, show=True, figsize=(10, 8)):
    """
    绘制饼图/环形图
    """
    setup_chinese_font()
    
    grouped = df.groupby(category_col)[value_col].sum()
    
    fig, ax = plt.subplots(figsize=figsize)
    
    explode = [0.05] * len(grouped)
    wedges, texts, autotexts = ax.pie(
        grouped.values,
        labels=grouped.index,
        colors=COLORS[:len(grouped)],
        autopct='%1.1f%%',
        startangle=90,
        explode=explode,
        wedgeprops={'edgecolor': 'white', 'linewidth': 2},
        textprops={'fontsize': 11}
    )
    
    for autotext in autotexts:
        autotext.set_fontsize(12)
        autotext.set_fontweight('bold')
    
    centre_circle = plt.Circle((0, 0), 0.70, fc='white')
    fig.gca().add_artist(centre_circle)
    
    ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
    ax.axis('equal')
    
    plt.legend(wedges, grouped.index, title=category_col, 
               loc="center left", bbox_to_anchor=(1, 0, 0.5, 1), fontsize=10)
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"饼图已保存至: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()
    
    return fig


def generate_all_charts(df, output_dir='output', show=False):
    """
    生成所有标准图表
    """
    print("\n" + "=" * 50)
    print("可视化图表生成")
    print("=" * 50)
    
    chart_paths = {}
    
    # 柱状图
    print("\n生成产品类别销售额柱状图...")
    bar_path = os.path.join(output_dir, 'category_sales_bar.png')
    plot_bar(df, save_path=bar_path, show=show)
    chart_paths['bar_chart'] = bar_path
    
    # 折线图（双Y轴）
    print("\n生成每日销售额与销量折线图...")
    line_path = os.path.join(output_dir, 'daily_sales_line.png')
    plot_line(df, value_cols=['销售额'], secondary_col='销量',
              save_path=line_path, show=show)
    chart_paths['line_chart'] = line_path
    
    # 饼图
    print("\n生成产品类别销售额占比饼图...")
    pie_path = os.path.join(output_dir, 'sales_pie.png')
    plot_pie(df, save_path=pie_path, show=show)
    chart_paths['pie_chart'] = pie_path
    
    print("\n所有图表生成完成！")
    
    return chart_paths
