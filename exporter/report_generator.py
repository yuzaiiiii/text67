# -*- coding: utf-8 -*-
"""
报告生成模块 (Report Generator Module)

职责：
- 生成结构化的分析报告
- 整合各模块的分析结果
- 支持多种报告格式（文本、HTML等）
- 提供可定制的报告模板

与其他模块的关系：
- 从 analyzer 模块获取分析结果
- 从 insights 模块获取业务洞察
- 使用 data_exporter 保存报告文件

设计原则：
- 模块化的报告结构
- 可扩展的报告格式
- 清晰的内容层次
- 支持自动化生成
"""

import pandas as pd
import numpy as np
import os
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime

from config import (
    TEXT_ENCODING,
    OUTPUT_DIR,
    OUTPUT_ANALYSIS_SUMMARY,
)

from analyzer.insights import (
    get_summary_metrics,
    generate_key_insights,
    format_insights_for_report
)


def create_report_header(report_title: str = "销售数据分析报告") -> str:
    """
    创建报告头部
    
    功能说明：
    - 生成报告的标题和元数据
    - 包含报告标题、生成时间等信息
    
    参数：
    :param report_title: 报告标题
    :return: 报告头部的文本字符串
    """
    lines = []
    lines.append("="*70)
    lines.append(f"{report_title:^70}")
    lines.append("="*70)
    lines.append("")
    lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")
    
    return "\n".join(lines)


def create_data_overview_section(df: pd.DataFrame) -> str:
    """
    创建数据概览部分
    
    功能说明：
    - 展示数据的基本信息
    - 包括数据形状、列名、数据类型等
    
    参数：
    :param df: 数据框
    :return: 数据概览的文本字符串
    """
    lines = []
    lines.append("-"*70)
    lines.append("【一、数据概览】")
    lines.append("-"*70)
    lines.append("")
    
    # 数据形状
    lines.append(f"1. 数据规模:")
    lines.append(f"   - 记录数: {len(df)} 条")
    lines.append(f"   - 字段数: {len(df.columns)} 个")
    lines.append("")
    
    # 数据列
    lines.append(f"2. 数据字段:")
    for col in df.columns:
        dtype = str(df[col].dtype)
        lines.append(f"   - {col} ({dtype})")
    lines.append("")
    
    # 数据预览（前5行）
    lines.append(f"3. 数据预览（前5行）:")
    lines.append("")
    
    # 格式化输出前5行
    preview_lines = df.head().to_string().split('\n')
    for line in preview_lines:
        lines.append(f"   {line}")
    lines.append("")
    
    return "\n".join(lines)


def create_statistics_section(stats_df: pd.DataFrame) -> str:
    """
    创建统计分析部分
    
    功能说明：
    - 展示描述性统计结果
    - 包括均值、标准差、分位数等
    
    参数：
    :param stats_df: 描述性统计数据框（来自 describe()）
    :return: 统计分析的文本字符串
    """
    lines = []
    lines.append("-"*70)
    lines.append("【二、统计分析】")
    lines.append("-"*70)
    lines.append("")
    
    lines.append("1. 描述性统计:")
    lines.append("")
    
    # 格式化统计结果
    stats_lines = stats_df.round(2).to_string().split('\n')
    for line in stats_lines:
        lines.append(f"   {line}")
    lines.append("")
    
    # 统计指标说明
    lines.append("2. 统计指标说明:")
    lines.append("   - count: 非空值数量")
    lines.append("   - mean: 平均值")
    lines.append("   - std: 标准差（衡量数据离散程度）")
    lines.append("   - min: 最小值")
    lines.append("   - 25%: 第一四分位数")
    lines.append("   - 50%: 中位数（第二四分位数）")
    lines.append("   - 75%: 第三四分位数")
    lines.append("   - max: 最大值")
    lines.append("")
    
    return "\n".join(lines)


def create_category_section(category_stats: pd.DataFrame,
                            sales_ranking: pd.Series,
                            margin_ranking: pd.Series) -> str:
    """
    创建产品类别分析部分
    
    功能说明：
    - 展示各类别的汇总统计
    - 包括销售额排名、利润率排名
    
    参数：
    :param category_stats: 类别统计数据框
    :param sales_ranking: 销售额排名 Series
    :param margin_ranking: 利润率排名 Series
    :return: 类别分析的文本字符串
    """
    lines = []
    lines.append("-"*70)
    lines.append("【三、产品类别分析】")
    lines.append("-"*70)
    lines.append("")
    
    # 汇总统计
    lines.append("1. 各类别汇总统计:")
    lines.append("")
    
    if not category_stats.empty:
        cat_lines = category_stats.to_string().split('\n')
        for line in cat_lines:
            lines.append(f"   {line}")
    lines.append("")
    
    # 销售额排名
    lines.append("2. 销售额排名（从高到低）:")
    lines.append("")
    
    for i, (category, sales) in enumerate(sales_ranking.items(), 1):
        lines.append(f"   {i}. {category}: CNY {sales:,}")
    lines.append("")
    
    # 利润率排名
    lines.append("3. 平均利润率排名（从高到低）:")
    lines.append("")
    
    for i, (category, margin) in enumerate(margin_ranking.items(), 1):
        lines.append(f"   {i}. {category}: {margin:.2f}%")
    lines.append("")
    
    return "\n".join(lines)


def create_correlation_section(corr_matrix: pd.DataFrame,
                               high_corr_pairs: List[Dict[str, Any]]) -> str:
    """
    创建相关性分析部分
    
    功能说明：
    - 展示相关性矩阵
    - 列出高度相关的变量对
    
    参数：
    :param corr_matrix: 相关性矩阵
    :param high_corr_pairs: 高度相关变量对列表
    :return: 相关性分析的文本字符串
    """
    lines = []
    lines.append("-"*70)
    lines.append("【四、相关性分析】")
    lines.append("-"*70)
    lines.append("")
    
    # 相关性矩阵
    lines.append("1. 相关性矩阵:")
    lines.append("")
    
    if not corr_matrix.empty:
        corr_lines = corr_matrix.round(3).to_string().split('\n')
        for line in corr_lines:
            lines.append(f"   {line}")
    lines.append("")
    
    # 高度相关变量对
    lines.append("2. 高度相关变量对:")
    lines.append("")
    
    if high_corr_pairs:
        for i, pair in enumerate(high_corr_pairs, 1):
            lines.append(f"   {i}. {pair['variable1']} 与 {pair['variable2']}")
            lines.append(f"      相关系数: {pair['correlation']:.3f}")
            lines.append(f"      相关性强度: {pair['strength']}")
            lines.append("")
    else:
        lines.append("   未发现高度相关的变量对")
        lines.append("")
    
    # 相关性解读
    lines.append("3. 相关性解读指南:")
    lines.append("   - 1.0 ~ 0.9: 极强相关")
    lines.append("   - 0.9 ~ 0.7: 强相关")
    lines.append("   - 0.7 ~ 0.5: 中等相关")
    lines.append("   - 0.5 ~ 0.3: 弱相关")
    lines.append("   - 0.3 ~ -0.3: 几乎无相关")
    lines.append("   注意: 相关性 ≠ 因果性")
    lines.append("")
    
    return "\n".join(lines)


def create_time_series_section(growth_df: pd.DataFrame,
                               key_points: Dict[str, Any],
                               value_col: str = '销售额') -> str:
    """
    创建时间序列分析部分
    
    功能说明：
    - 展示时间趋势和增长率
    - 识别关键节点（高峰、低谷）
    
    参数：
    :param growth_df: 包含增长率的数据框
    :param key_points: 关键节点信息
    :param value_col: 分析的数值列名
    :return: 时间序列分析的文本字符串
    """
    lines = []
    lines.append("-"*70)
    lines.append("【五、时间序列分析】")
    lines.append("-"*70)
    lines.append("")
    
    # 增长率数据
    lines.append(f"1. {value_col}日环比变化:")
    lines.append("")
    
    # 显示关键列
    display_cols = [col for col in ['日期', value_col, f'{value_col}环比'] if col in growth_df.columns]
    
    if display_cols:
        df_display = growth_df[display_cols].copy()
        if f'{value_col}环比' in df_display.columns:
            df_display[f'{value_col}环比'] = df_display[f'{value_col}环比'].round(2)
        
        ts_lines = df_display.to_string().split('\n')
        for line in ts_lines:
            lines.append(f"   {line}")
    lines.append("")
    
    # 关键节点
    lines.append("2. 关键节点分析:")
    lines.append("")
    
    if key_points.get('peak'):
        peak = key_points['peak']
        lines.append(f"   销售高峰:")
        lines.append(f"      - 日期: {peak.get('date', 'N/A')}")
        lines.append(f"      - {value_col}: {peak.get('value', 0):,}")
        if key_points.get('peak_vs_mean'):
            lines.append(f"      - 与均值比率: {key_points['peak_vs_mean']:.2f} 倍")
    
    if key_points.get('valley'):
        valley = key_points['valley']
        lines.append(f"")
        lines.append(f"   销售低谷:")
        lines.append(f"      - 日期: {valley.get('date', 'N/A')}")
        lines.append(f"      - {value_col}: {valley.get('value', 0):,}")
        if key_points.get('valley_vs_mean'):
            lines.append(f"      - 与均值比率: {key_points['valley_vs_mean']:.2f} 倍")
    
    lines.append("")
    
    return "\n".join(lines)


def create_insights_section(insights: Dict[str, Any]) -> str:
    """
    创建洞察和建议部分
    
    功能说明：
    - 整合业务洞察
    - 提供可执行的建议
    
    参数：
    :param insights: 洞察数据字典
    :return: 洞察部分的文本字符串
    """
    lines = []
    lines.append("-"*70)
    lines.append("【六、业务洞察与建议】")
    lines.append("-"*70)
    lines.append("")
    
    # 使用 insights 模块的格式化函数
    formatted = format_insights_for_report(insights)
    lines.append(formatted)
    
    return "\n".join(lines)


def create_report_footer() -> str:
    """
    创建报告尾部
    
    功能说明：
    - 生成报告的结尾部分
    - 包含免责声明等信息
    
    :return: 报告尾部的文本字符串
    """
    lines = []
    lines.append("-"*70)
    lines.append("报告结束")
    lines.append("-"*70)
    lines.append("")
    lines.append("免责声明:")
    lines.append("   本报告基于提供的数据自动生成，仅供参考。")
    lines.append("   业务决策请结合实际情况和专业判断。")
    lines.append("")
    
    return "\n".join(lines)


def generate_analysis_report(df: pd.DataFrame,
                             analysis_results: Dict[str, Any] = None,
                             report_title: str = "销售数据分析报告") -> str:
    """
    生成完整的分析报告
    
    功能说明：
    - 整合所有分析模块的结果
    - 生成结构化的完整报告
    - 可选择保存到文件
    
    参数：
    :param df: 数据框
    :param analysis_results: 预计算的分析结果（可选）
    :param report_title: 报告标题
    :return: 完整的报告文本
    
    使用示例：
    >>> report = generate_analysis_report(df)
    >>> print(report)
    """
    # 报告部分列表
    report_parts = []
    
    # 1. 报告头部
    report_parts.append(create_report_header(report_title))
    
    # 2. 数据概览
    report_parts.append(create_data_overview_section(df))
    
    # 3. 统计分析
    if analysis_results and 'basic_stats' in analysis_results:
        report_parts.append(create_statistics_section(analysis_results['basic_stats']))
    
    # 4. 产品类别分析
    if analysis_results:
        cat_stats = analysis_results.get('category_stats', pd.DataFrame())
        # 从数据计算排名
        from analyzer.category_analyzer import rank_categories_by_sales, rank_categories_by_margin
        sales_ranking = rank_categories_by_sales(df)
        margin_ranking = rank_categories_by_margin(df)
        report_parts.append(create_category_section(cat_stats, sales_ranking, margin_ranking))
    
    # 5. 相关性分析
    if analysis_results and 'correlation' in analysis_results:
        from analyzer.correlation_analyzer import find_highly_correlated_pairs
        corr_matrix = analysis_results['correlation']
        high_corr_pairs = find_highly_correlated_pairs(corr_matrix)
        report_parts.append(create_correlation_section(corr_matrix, high_corr_pairs))
    
    # 6. 时间序列分析
    from analyzer.time_series_analyzer import calculate_growth_rates, identify_key_points
    growth_df = calculate_growth_rates(df)
    key_points = identify_key_points(df)
    report_parts.append(create_time_series_section(growth_df, key_points))
    
    # 7. 业务洞察
    insights = generate_key_insights(df)
    report_parts.append(create_insights_section(insights))
    
    # 8. 报告尾部
    report_parts.append(create_report_footer())
    
    # 合并所有部分
    full_report = "\n".join(report_parts)
    
    return full_report


def save_report_to_file(report_content: str,
                        file_path: str = None,
                        encoding: str = None) -> bool:
    """
    将报告保存到文件
    
    功能说明：
    - 将报告内容写入文本文件
    - 处理编码问题
    
    参数：
    :param report_content: 报告内容字符串
    :param file_path: 文件路径
    :param encoding: 编码格式
    :return: 是否成功保存
    """
    if encoding is None:
        encoding = TEXT_ENCODING
    
    if file_path is None:
        # 使用默认路径
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(script_dir))
        file_path = os.path.join(project_root, OUTPUT_DIR, OUTPUT_ANALYSIS_SUMMARY)
    
    try:
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        # 写入文件
        with open(file_path, 'w', encoding=encoding) as f:
            f.write(report_content)
        
        print(f"报告已保存至: {file_path}")
        return True
        
    except Exception as e:
        print(f"保存报告失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def create_report_summary(df: pd.DataFrame,
                          analysis_results: Dict[str, Any] = None) -> str:
    """
    创建精简版报告摘要
    
    功能说明：
    - 生成简洁的报告摘要
    - 适用于快速查看或邮件通知
    
    参数：
    :param df: 数据框
    :param analysis_results: 分析结果
    :return: 报告摘要文本
    """
    lines = []
    lines.append("="*50)
    lines.append("分析报告摘要")
    lines.append("="*50)
    lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")
    
    # 关键指标
    summary = get_summary_metrics(df)
    lines.append("【关键指标】")
    lines.append(f"  总销售额: CNY {summary['total_sales']:,}")
    lines.append(f"  总利润: CNY {summary['total_profit']:,}")
    lines.append(f"  平均利润率: {summary['avg_margin']:.2f}%")
    lines.append(f"  数据记录数: {summary['total_records']} 条")
    lines.append("")
    
    # 产品类别（如果有）
    from analyzer.category_analyzer import rank_categories_by_sales
    sales_ranking = rank_categories_by_sales(df)
    
    if not sales_ranking.empty:
        lines.append("【销售排名 Top 3】")
        for i, (category, sales) in enumerate(sales_ranking.head(3).items(), 1):
            lines.append(f"  {i}. {category}: CNY {sales:,}")
        lines.append("")
    
    lines.append("="*50)
    
    return "\n".join(lines)


# ==================== 模块功能说明 ====================
"""
报告生成模块 (report_generator.py) 功能总览：

1. 报告结构函数
   - create_report_header(): 创建报告头部
   - create_report_footer(): 创建报告尾部

2. 内容生成函数
   - create_data_overview_section(): 数据概览部分
   - create_statistics_section(): 统计分析部分
   - create_category_section(): 产品类别分析部分
   - create_correlation_section(): 相关性分析部分
   - create_time_series_section(): 时间序列分析部分
   - create_insights_section(): 洞察与建议部分

3. 报告生成函数
   - generate_analysis_report(): 生成完整分析报告
   - create_report_summary(): 创建精简版报告摘要

4. 文件保存函数
   - save_report_to_file(): 保存报告到文件

报告结构设计：

完整报告包含以下部分：
1. 报告头部（标题、生成时间）
2. 数据概览（数据规模、字段、预览）
3. 统计分析（描述性统计）
4. 产品类别分析（排名、对比）
5. 相关性分析（变量关系）
6. 时间序列分析（趋势、增长率）
7. 业务洞察与建议
8. 报告尾部（免责声明）

使用场景：

完整报告：
- 用于详细分析和存档
- 包含所有分析维度
- 适合深度业务分析

报告摘要：
- 用于快速了解
- 包含关键指标和 Top 排名
- 适合邮件通知或仪表盘

使用建议：
- 日常分析：使用 generate_analysis_report() 生成完整报告
- 快速汇报：使用 create_report_summary() 获取摘要
- 定期保存：将报告保存到文件，便于追溯和对比
"""
