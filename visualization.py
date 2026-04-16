# -*- coding: utf-8 -*-
"""
可视化模块 (Visualization Module)

职责：
- 生成各种类型的统计图表
- 处理中文显示问题
- 保存图表到文件
- 提供图表展示功能

与其他模块的关系：
- 上游：analyzer 模块（分析结果）
- 下游：exporter 模块（图表持久化）

职责划分说明：
【本模块负责】
- 图表类型选择和参数配置
- 图表样式和布局设计
- 中文显示处理
- 图表保存到文件
- 图表展示（show）

【其他模块负责】
- 数据准备和分析 → analyzer 模块
- 图表持久化管理 → exporter 模块
- 数据质量报告 → data_loader 模块

设计原则：
- 单一图表类型 = 单一函数
- 可配置的样式参数
- 完善的中文支持
- 保存和展示分离
"""

import matplotlib.pyplot as plt
import matplotlib
from matplotlib.font_manager import FontProperties
import pandas as pd
import numpy as np
import os
from typing import Dict, Any, List, Tuple, Optional

from config import (
    COL_DATE,
    COL_CATEGORY,
    COL_SALES,
    COL_QUANTITY,
    COL_PROFIT,
    DEFAULT_FIG_SIZE,
    LARGE_FIG_SIZE,
    DEFAULT_DPI,
    DEFAULT_COLORS,
    BAR_CONFIG,
    PIE_CONFIG,
    LINE_CONFIG,
    WINDOWS_FONTS,
    FONT_NAMES,
)


def setup_chinese_font() -> Optional[FontProperties]:
    """
    设置中文字体，解决中文显示问题
    
    功能说明：
    - 尝试多种中文字体，确保图表中中文正常显示
    - 设置 matplotlib 的字体参数
    - 处理负号显示问题
    
    返回值：
    :return: FontProperties 对象，如果所有字体都失败返回 None
    
    字体优先级：
    1. 黑体 (simhei.ttf)
    2. 微软雅黑 (msyh.ttc)
    3. 楷体 (simkai.ttf)
    4. 宋体 (simsun.ttc)
    
    使用示例：
    >>> font = setup_chinese_font()
    >>> # 之后的绘图会自动使用中文字体
    """
    # 解决负号显示问题
    matplotlib.rcParams['axes.unicode_minus'] = False
    
    # 尝试各种中文字体
    for font_path, font_name in zip(WINDOWS_FONTS, FONT_NAMES.values()):
        try:
            if os.path.exists(font_path):
                font = FontProperties(fname=font_path, size=12)
                plt.rcParams['font.sans-serif'] = [font_name]
                return font
        except Exception:
            continue
    
    # 如果都失败，尝试使用系统默认字体
    try:
        plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'Microsoft YaHei']
        return None
    except Exception:
        print("警告: 无法设置中文字体，图表中的中文可能显示为方块")
        return None


def plot_bar_chart(df: pd.DataFrame,
                    x_col: str = COL_CATEGORY,
                    y_col: str = COL_SALES,
                    agg_func: str = 'sum',
                    title: str = None,
                    xlabel: str = None,
                    ylabel: str = None,
                    sort_values: bool = True,
                    ascending: bool = False,
                    show_labels: bool = True,
                    figsize: Tuple[int, int] = None,
                    colors: List[str] = None,
                    save_path: str = None,
                    show_plot: bool = True) -> Optional[plt.Figure]:
    """
    绘制柱状图
    
    功能说明：
    - 绘制单一系列的柱状图
    - 支持数据聚合（sum, mean, count 等）
    - 支持排序和数据标签
    - 可保存到文件或显示
    
    参数：
    :param df: 数据框
    :param x_col: X 轴列名，默认产品类别
    :param y_col: Y 轴列名，默认销售额
    :param agg_func: 聚合函数，可选 'sum', 'mean', 'count', 'min', 'max'
    :param title: 图表标题
    :param xlabel: X 轴标签
    :param ylabel: Y 轴标签
    :param sort_values: 是否按 Y 值排序，默认 True
    :param ascending: 排序方向，默认 False（降序）
    :param show_labels: 是否显示数据标签，默认 True
    :param figsize: 图表尺寸，默认使用配置中的 DEFAULT_FIG_SIZE
    :param colors: 柱状图颜色列表
    :param save_path: 保存路径，None 表示不保存
    :param show_plot: 是否显示图表，默认 True
    :return: matplotlib Figure 对象
    
    使用示例：
    >>> # 按产品类别统计总销售额
    >>> plot_bar_chart(df, x_col='产品类别', y_col='销售额', agg_func='sum')
    >>> 
    >>> # 保存到文件
    >>> plot_bar_chart(df, save_path='output/bar_chart.png', show_plot=False)
    """
    # 设置中文字体
    setup_chinese_font()
    
    # 默认参数
    if figsize is None:
        figsize = DEFAULT_FIG_SIZE
    if colors is None:
        colors = DEFAULT_COLORS
    
    # 数据聚合
    if agg_func:
        grouped = df.groupby(x_col)[y_col].agg(agg_func)
    else:
        grouped = df.set_index(x_col)[y_col]
    
    # 排序
    if sort_values:
        grouped = grouped.sort_values(ascending=ascending)
    
    categories = grouped.index.tolist()
    values = grouped.values.tolist()
    
    # 创建图表
    fig, ax = plt.subplots(figsize=figsize)
    
    # 绘制柱状图
    bars = ax.bar(
        categories,
        values,
        color=colors[:len(categories)],
        **BAR_CONFIG
    )
    
    # 添加数据标签
    if show_labels:
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height + (max(values) * 0.02 if values else 0),
                f'{int(height):,}' if height == int(height) else f'{height:.2f}',
                ha='center',
                va='bottom',
                fontsize=10,
                fontweight='bold'
            )
    
    # 设置标题和标签
    if title:
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=12, fontweight='medium')
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=12, fontweight='medium')
    
    # 设置网格
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    ax.set_axisbelow(True)
    
    # 设置刻度字体
    plt.xticks(rotation=0, fontsize=11)
    plt.yticks(fontsize=11)
    
    plt.tight_layout()
    
    # 保存图表
    if save_path:
        directory = os.path.dirname(save_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        plt.savefig(save_path, dpi=DEFAULT_DPI, bbox_inches='tight')
        print(f"柱状图已保存至: {save_path}")
    
    # 显示图表
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    
    return fig


def plot_line_chart(df: pd.DataFrame,
                    x_col: str = COL_DATE,
                    y_cols: List[str] = None,
                    title: str = None,
                    xlabel: str = None,
                    ylabel: str = None,
                    secondary_y_col: str = None,
                    secondary_ylabel: str = None,
                    markers: bool = True,
                    show_labels: bool = True,
                    figsize: Tuple[int, int] = None,
                    colors: List[str] = None,
                    save_path: str = None,
                    show_plot: bool = True) -> Optional[plt.Figure]:
    """
    绘制折线图
    
    功能说明：
    - 绘制单系列或多系列折线图
    - 支持双 Y 轴（主 Y 轴和次 Y 轴）
    - 支持数据点标记和标签
    
    参数：
    :param df: 数据框
    :param x_col: X 轴列名，默认日期
    :param y_cols: 主 Y 轴的列名列表
    :param title: 图表标题
    :param xlabel: X 轴标签
    :param ylabel: 主 Y 轴标签
    :param secondary_y_col: 次 Y 轴的列名（用于双轴图）
    :param secondary_ylabel: 次 Y 轴标签
    :param markers: 是否显示数据点标记，默认 True
    :param show_labels: 是否显示数据标签，默认 True
    :param figsize: 图表尺寸
    :param colors: 线条颜色列表
    :param save_path: 保存路径
    :param show_plot: 是否显示图表
    :return: matplotlib Figure 对象
    
    使用示例：
    >>> # 单一系列折线图
    >>> plot_line_chart(df, x_col='日期', y_cols=['销售额'])
    >>> 
    >>> # 双 Y 轴折线图（销售额和销量）
    >>> plot_line_chart(
    ...     df, 
    ...     x_col='日期', 
    ...     y_cols=['销售额'],
    ...     secondary_y_col='销量',
    ...     secondary_ylabel='销量 (件)'
    ... )
    """
    # 设置中文字体
    setup_chinese_font()
    
    # 默认参数
    if figsize is None:
        figsize = LARGE_FIG_SIZE
    if colors is None:
        colors = DEFAULT_COLORS
    if y_cols is None:
        y_cols = [COL_SALES]
    
    # 按 X 轴排序
    df_sorted = df.sort_values(by=x_col).copy()
    
    # 处理 X 轴显示格式
    if pd.api.types.is_datetime64_any_dtype(df_sorted[x_col]):
        x_values = df_sorted[x_col].dt.strftime('%m-%d').tolist()
    else:
        x_values = df_sorted[x_col].astype(str).tolist()
    
    # 创建图表
    fig, ax1 = plt.subplots(figsize=figsize)
    
    lines = []
    labels = []
    
    # 绘制主 Y 轴系列
    for i, y_col in enumerate(y_cols):
        color = colors[i % len(colors)]
        y_values = df_sorted[y_col].tolist()
        
        line, = ax1.plot(
            x_values,
            y_values,
            color=color,
            marker='o' if markers else None,
            markersize=8 if markers else None,
            linewidth=2,
            label=y_col
        )
        lines.append(line)
        labels.append(y_col)
        
        # 添加数据标签
        if show_labels:
            for j, (x, y) in enumerate(zip(x_values, y_values)):
                ax1.text(
                    j,
                    y + (max(y_values) * 0.02 if y_values else 0),
                    f'{int(y):,}' if y == int(y) else f'{y:.2f}',
                    ha='center',
                    va='bottom',
                    fontsize=9,
                    color=color
                )
    
    # 设置主 Y 轴
    if ylabel:
        ax1.set_ylabel(ylabel, fontsize=12, fontweight='medium')
    ax1.tick_params(axis='y', labelsize=11)
    ax1.grid(axis='y', linestyle='--', alpha=0.7)
    
    # 绘制次 Y 轴（如果有）
    ax2 = None
    if secondary_y_col and secondary_y_col in df_sorted.columns:
        ax2 = ax1.twinx()
        color = colors[len(y_cols) % len(colors)]
        y_values = df_sorted[secondary_y_col].tolist()
        
        line, = ax2.plot(
            x_values,
            y_values,
            color=color,
            marker='s' if markers else None,
            markersize=8 if markers else None,
            linewidth=2,
            label=secondary_y_col
        )
        lines.append(line)
        labels.append(secondary_y_col)
        
        # 设置次 Y 轴
        if secondary_ylabel:
            ax2.set_ylabel(secondary_ylabel, fontsize=12, fontweight='medium', color=color)
        ax2.tick_params(axis='y', labelcolor=color, labelsize=11)
        
        # 添加次 Y 轴数据标签
        if show_labels:
            for j, (x, y) in enumerate(zip(x_values, y_values)):
                ax2.text(
                    j,
                    y + (max(y_values) * 0.02 if y_values else 0),
                    f'{int(y):,}' if y == int(y) else f'{y:.2f}',
                    ha='center',
                    va='bottom',
                    fontsize=9,
                    color=color
                )
    
    # 添加图例
    if lines:
        ax1.legend(lines, labels, loc='upper left', fontsize=11)
    
    # 设置标题和 X 轴标签
    if title:
        ax1.set_title(title, fontsize=16, fontweight='bold', pad=20)
    if xlabel:
        ax1.set_xlabel(xlabel, fontsize=12, fontweight='medium')
    
    plt.xticks(rotation=0, fontsize=11)
    plt.tight_layout()
    
    # 保存图表
    if save_path:
        directory = os.path.dirname(save_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        plt.savefig(save_path, dpi=DEFAULT_DPI, bbox_inches='tight')
        print(f"折线图已保存至: {save_path}")
    
    # 显示图表
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    
    return fig


def plot_pie_chart(df: pd.DataFrame,
                   category_col: str = COL_CATEGORY,
                   value_col: str = COL_SALES,
                   agg_func: str = 'sum',
                   title: str = None,
                   autopct: str = '%1.1f%%',
                   donut: bool = True,
                   explode: bool = True,
                   figsize: Tuple[int, int] = None,
                   colors: List[str] = None,
                   save_path: str = None,
                   show_plot: bool = True) -> Optional[plt.Figure]:
    """
    绘制饼图/环形图
    
    功能说明：
    - 绘制饼图或环形图
    - 显示各类别的占比
    - 支持突出显示（explode）
    
    参数：
    :param df: 数据框
    :param category_col: 类别列名，默认产品类别
    :param value_col: 数值列名，默认销售额
    :param agg_func: 聚合函数
    :param title: 图表标题
    :param autopct: 百分比显示格式，默认 '%1.1f%%'
    :param donut: 是否为环形图（甜甜圈图），默认 True
    :param explode: 是否突出显示各部分，默认 True
    :param figsize: 图表尺寸
    :param colors: 颜色列表
    :param save_path: 保存路径
    :param show_plot: 是否显示图表
    :return: matplotlib Figure 对象
    
    使用示例：
    >>> # 标准饼图
    >>> plot_pie_chart(df, category_col='产品类别', value_col='销售额')
    >>> 
    >>> # 环形图（甜甜圈）
    >>> plot_pie_chart(df, donut=True)
    """
    # 设置中文字体
    setup_chinese_font()
    
    # 默认参数
    if figsize is None:
        figsize = LARGE_FIG_SIZE
    if colors is None:
        colors = DEFAULT_COLORS
    
    # 数据聚合
    if agg_func:
        grouped = df.groupby(category_col)[value_col].agg(agg_func)
    else:
        grouped = df.set_index(category_col)[value_col]
    
    categories = grouped.index.tolist()
    values = grouped.values.tolist()
    
    # 创建图表
    fig, ax = plt.subplots(figsize=figsize)
    
    # 准备 explode 参数
    explode_values = [0.05] * len(categories) if explode else None
    
    # 绘制饼图
    # 注意：PIE_CONFIG 中已包含 startangle 等配置，不需要重复传递
    wedges, texts, autotexts = ax.pie(
        values,
        labels=categories,
        colors=colors[:len(categories)],
        autopct=autopct,
        explode=explode_values,
        **PIE_CONFIG
    )
    
    # 设置百分比文本样式
    for autotext in autotexts:
        autotext.set_fontsize(12)
        autotext.set_fontweight('bold')
    
    # 环形图效果
    if donut:
        centre_circle = plt.Circle((0, 0), 0.70, fc='white')
        fig.gca().add_artist(centre_circle)
    
    # 设置标题
    if title:
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    
    ax.axis('equal')  # 保证饼图是圆形
    
    # 添加图例
    plt.legend(
        wedges,
        categories,
        title=category_col,
        loc="center left",
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    )
    
    plt.tight_layout()
    
    # 保存图表
    if save_path:
        directory = os.path.dirname(save_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        plt.savefig(save_path, dpi=DEFAULT_DPI, bbox_inches='tight')
        print(f"饼图已保存至: {save_path}")
    
    # 显示图表
    if show_plot:
        plt.show()
    else:
        plt.close(fig)
    
    return fig


def generate_all_charts(df: pd.DataFrame,
                        output_dir: str = None,
                        show_plots: bool = True) -> Dict[str, str]:
    """
    生成所有标准图表（便捷函数）
    
    功能说明：
    - 生成一套完整的分析图表
    - 包括柱状图、折线图、饼图
    - 可选择保存到文件
    
    参数：
    :param df: 数据框
    :param output_dir: 输出目录，None 表示不保存
    :param show_plots: 是否显示图表
    :return: 图表路径字典
    
    使用示例：
    >>> chart_paths = generate_all_charts(df, output_dir='output', show_plots=False)
    >>> print(f"生成的图表: {list(chart_paths.keys())}")
    """
    print("\n" + "="*60)
    print("可视化图表生成")
    print("="*60)
    
    chart_paths = {}
    
    # 确保输出目录
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 1. 产品类别销售额柱状图
    print("\n生成产品类别销售额柱状图...")
    bar_path = os.path.join(output_dir, 'category_sales_bar.png') if output_dir else None
    plot_bar_chart(
        df,
        x_col=COL_CATEGORY,
        y_col=COL_SALES,
        agg_func='sum',
        title='各产品类别销售额对比',
        xlabel='产品类别',
        ylabel='销售额 (元)',
        save_path=bar_path,
        show_plot=show_plots
    )
    if bar_path:
        chart_paths['bar_chart'] = bar_path
    
    # 2. 每日销售额与销量折线图
    print("\n生成每日销售额与销量折线图...")
    line_path = os.path.join(output_dir, 'daily_sales_line.png') if output_dir else None
    
    # 检查是否有日期列
    if COL_DATE in df.columns:
        plot_line_chart(
            df,
            x_col=COL_DATE,
            y_cols=[COL_SALES],
            secondary_y_col=COL_QUANTITY,
            title='每日销售额与销量趋势',
            xlabel='日期',
            ylabel='销售额 (元)',
            secondary_ylabel='销量 (件)',
            save_path=line_path,
            show_plot=show_plots
        )
        if line_path:
            chart_paths['line_chart'] = line_path
    else:
        print("警告: 未找到日期列，跳过折线图生成")
    
    # 3. 产品类别销售额占比饼图
    print("\n生成产品类别销售额占比饼图...")
    pie_path = os.path.join(output_dir, 'sales_pie.png') if output_dir else None
    plot_pie_chart(
        df,
        category_col=COL_CATEGORY,
        value_col=COL_SALES,
        agg_func='sum',
        title='各产品类别销售额占比分布',
        donut=True,
        save_path=pie_path,
        show_plot=show_plots
    )
    if pie_path:
        chart_paths['pie_chart'] = pie_path
    
    print("\n所有图表生成完成！")
    
    return chart_paths


# ==================== 模块功能说明 ====================
"""
可视化模块 (visualization.py) 功能总览：

1. 字体设置函数
   - setup_chinese_font(): 设置中文字体，解决中文显示问题

2. 基础图表函数
   - plot_bar_chart(): 绘制柱状图（支持聚合、排序、数据标签）
   - plot_line_chart(): 绘制折线图（支持多系列、双Y轴）
   - plot_pie_chart(): 绘制饼图/环形图

3. 便捷函数
   - generate_all_charts(): 生成完整的图表集合

图表类型选择指南：

柱状图适用场景：
✅ 不同类别的对比分析
✅ 排名展示
✅ 时间序列的离散数据

折线图适用场景：
✅ 趋势分析
✅ 时间序列的连续数据
✅ 多变量对比（双Y轴）

饼图适用场景：
✅ 占比分析
✅ 组成结构展示
✅ 类别数量较少时（建议不超过5-6类）

设计原则：

1. 可配置性
   - 所有图表参数都可以灵活配置
   - 使用配置模块统一管理默认值

2. 中文支持
   - 自动检测并设置中文字体
   - 支持多种字体备选

3. 职责清晰
   - 本模块只负责图表生成
   - 数据准备由其他模块负责
   - 持久化由 exporter 模块负责

4. 用户友好
   - 详细的文档字符串
   - 清晰的使用示例
   - 合理的默认参数
"""
