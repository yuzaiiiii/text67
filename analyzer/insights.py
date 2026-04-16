# -*- coding: utf-8 -*-
"""
数据洞察模块 (Insights Module)

职责：
- 整合所有分析结果，生成业务洞察
- 将技术指标转化为业务语言
- 提供可执行的建议
- 生成总结性报告

与其他模块的关系：
- 从 basic_stats, category_analyzer, correlation_analyzer, time_series_analyzer 获取分析结果
- 为 report_generator 提供洞察内容
- 为可视化提供主题建议

设计原则：
- 洞察要具体、可执行
- 结合数据和业务知识
- 区分"是什么"和"意味着什么"
- 提供建议而不是只是描述
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional

from config import (
    COL_DATE,
    COL_CATEGORY,
    COL_SALES,
    COL_QUANTITY,
    COL_COST,
    COL_PROFIT,
    COL_PROFIT_MARGIN,
    COL_UNIT_PRICE,
)


def get_summary_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    """
    获取关键汇总指标
    
    功能说明：
    - 计算数据的关键汇总指标
    - 提供数据概览的快速访问
    
    参数：
    :param df: 输入的数据框
    :return: 包含关键指标的字典
    
    返回示例：
    {
        'total_records': 8,
        'total_sales': 78400,
        'total_profit': 33180,
        'total_quantity': 476,
        'avg_margin': 43.74,
        'avg_sales_per_day': 9800.0,
        'date_range': {
            'start': '2025-01-01',
            'end': '2025-01-08',
            'days': 8
        }
    }
    
    使用示例：
    >>> summary = get_summary_metrics(df)
    >>> print(f"总销售额: {summary['total_sales']:,}")
    >>> print(f"平均利润率: {summary['avg_margin']:.2f}%")
    """
    summary = {
        'total_records': len(df),
        'total_sales': 0,
        'total_profit': 0,
        'total_quantity': 0,
        'avg_margin': 0,
        'avg_sales_per_day': 0,
        'date_range': {
            'start': None,
            'end': None,
            'days': 0
        }
    }
    
    # 计算数值指标
    if COL_SALES in df.columns:
        summary['total_sales'] = int(df[COL_SALES].sum())
    
    if COL_PROFIT in df.columns:
        summary['total_profit'] = int(df[COL_PROFIT].sum())
    
    if COL_QUANTITY in df.columns:
        summary['total_quantity'] = int(df[COL_QUANTITY].sum())
    
    if COL_PROFIT_MARGIN in df.columns:
        summary['avg_margin'] = float(df[COL_PROFIT_MARGIN].mean())
    
    # 计算日均销售额
    if COL_DATE in df.columns:
        df_sorted = df.sort_values(COL_DATE)
        
        start_date = df_sorted[COL_DATE].min()
        end_date = df_sorted[COL_DATE].max()
        
        if pd.api.types.is_datetime64_any_dtype(df[COL_DATE]):
            summary['date_range']['start'] = start_date.strftime('%Y-%m-%d')
            summary['date_range']['end'] = end_date.strftime('%Y-%m-%d')
            days = (end_date - start_date).days + 1
            summary['date_range']['days'] = days
            
            if days > 0 and COL_SALES in df.columns:
                summary['avg_sales_per_day'] = float(summary['total_sales'] / days)
        else:
            summary['date_range']['start'] = str(start_date)
            summary['date_range']['end'] = str(end_date)
    
    return summary


def generate_key_insights(df: pd.DataFrame) -> Dict[str, Any]:
    """
    生成关键业务洞察
    
    功能说明：
    - 分析数据中的关键模式和趋势
    - 将技术指标转化为业务洞察
    - 提供可执行的建议
    
    参数：
    :param df: 输入的数据框
    :return: 包含洞察内容的字典
    
    洞察类型：
    - 销售表现洞察
    - 产品类别洞察
    - 利润率洞察
    - 成本效率洞察
    - 趋势洞察
    
    使用示例：
    >>> insights = generate_key_insights(df)
    >>> for insight in insights['key_findings']:
    ...     print(f"• {insight}")
    """
    insights = {
        'summary': get_summary_metrics(df),
        'key_findings': [],
        'opportunities': [],
        'warnings': [],
        'recommendations': []
    }
    
    summary = insights['summary']
    
    # 1. 销售表现洞察
    if summary['total_sales'] > 0:
        insights['key_findings'].append(
            f"分析期间内总销售额达到 CNY {summary['total_sales']:,}，"
            f"日均销售额约 CNY {summary['avg_sales_per_day']:,.0f}"
        )
    
    if summary['total_profit'] > 0:
        profit_margin_text = ""
        if summary['avg_margin'] >= 50:
            profit_margin_text = "利润率表现优异"
        elif summary['avg_margin'] >= 40:
            profit_margin_text = "利润率表现良好"
        elif summary['avg_margin'] >= 30:
            profit_margin_text = "利润率一般"
        else:
            profit_margin_text = "利润率偏低，需要关注"
        
        insights['key_findings'].append(
            f"总利润 CNY {summary['total_profit']:,}，"
            f"平均利润率 {summary['avg_margin']:.2f}%，{profit_margin_text}"
        )
    
    # 2. 产品类别分析（如果有类别列）
    if COL_CATEGORY in df.columns:
        # 按类别汇总
        category_sales = df.groupby(COL_CATEGORY)[COL_SALES].sum() if COL_SALES in df.columns else pd.Series()
        category_margin = df.groupby(COL_CATEGORY)[COL_PROFIT_MARGIN].mean() if COL_PROFIT_MARGIN in df.columns else pd.Series()
        
        if not category_sales.empty:
            # 找出销售最好和最差的类别
            top_category = category_sales.idxmax()
            top_sales = category_sales.max()
            bottom_category = category_sales.idxmin()
            bottom_sales = category_sales.min()
            
            # 计算销售占比
            total_sales = category_sales.sum()
            top_share = (top_sales / total_sales * 100) if total_sales > 0 else 0
            
            insights['key_findings'].append(
                f"销售额最高的产品类别是'{top_category}'，"
                f"贡献 CNY {top_sales:,}，占总销售额的 {top_share:.1f}%"
            )
            
            if top_share > 50:
                insights['warnings'].append(
                    f"'{top_category}' 类别贡献了超过一半的销售额，"
                    f"存在过度依赖单一品类的风险，建议优化产品组合"
                )
            
            if bottom_sales < top_sales * 0.3:
                insights['opportunities'].append(
                    f"'{bottom_category}' 类别销售额相对较低（CNY {bottom_sales:,}），"
                    f"存在增长机会，可以考虑加强营销或调整策略"
                )
        
        # 利润率分析
        if not category_margin.empty:
            high_margin_category = category_margin.idxmax()
            high_margin = category_margin.max()
            low_margin_category = category_margin.idxmin()
            low_margin = category_margin.min()
            
            if high_margin >= 45:
                insights['key_findings'].append(
                    f"'{high_margin_category}' 类别利润率最高（{high_margin:.2f}%），"
                    f"是高盈利品类，建议优先发展"
                )
            
            if low_margin < 35:
                insights['warnings'].append(
                    f"'{low_margin_category}' 类别利润率偏低（{low_margin:.2f}%），"
                    f"建议评估成本结构或调整定价策略"
                )
    
    # 3. 单价与销量关系分析
    if COL_UNIT_PRICE in df.columns and COL_QUANTITY in df.columns:
        # 简单的相关性判断
        high_price_rows = df[df[COL_UNIT_PRICE] > df[COL_UNIT_PRICE].median()]
        low_price_rows = df[df[COL_UNIT_PRICE] <= df[COL_UNIT_PRICE].median()]
        
        if not high_price_rows.empty and not low_price_rows.empty:
            avg_quantity_high_price = high_price_rows[COL_QUANTITY].mean()
            avg_quantity_low_price = low_price_rows[COL_QUANTITY].mean()
            
            if avg_quantity_high_price < avg_quantity_low_price * 0.5:
                insights['key_findings'].append(
                    f"高单价产品（单价 > {df[COL_UNIT_PRICE].median():.0f}）的销量"
                    f"明显低于低单价产品，符合价格需求曲线规律"
                )
    
    # 4. 成本效率分析
    if COL_COST in df.columns and COL_SALES in df.columns:
        cost_ratio = (df[COL_COST].sum() / df[COL_SALES].sum() * 100) if df[COL_SALES].sum() > 0 else 0
        
        if cost_ratio > 60:
            insights['warnings'].append(
                f"成本占销售额的比例较高（{cost_ratio:.1f}%），"
                f"建议关注成本控制和供应链优化"
            )
        elif cost_ratio < 40:
            insights['key_findings'].append(
                f"成本控制表现良好，成本占销售额比例为 {cost_ratio:.1f}%"
            )
    
    # 5. 生成建议
    if insights['warnings']:
        insights['recommendations'].append(
            "建议优先关注警告中提到的问题，特别是过度依赖单一品类和低利润率问题"
        )
    
    if insights['opportunities']:
        insights['recommendations'].append(
            "建议抓住机会点，加强低销售品类的市场推广"
        )
    
    # 添加通用建议
    if len(insights['recommendations']) == 0:
        insights['recommendations'].append(
            "整体表现稳定，建议持续监控关键指标，适时优化策略"
        )
    
    return insights


def format_insights_for_report(insights: Dict[str, Any]) -> str:
    """
    将洞察格式化为报告文本
    
    功能说明：
    - 将结构化的洞察数据转换为人类可读的文本
    - 用于生成报告文件
    
    参数：
    :param insights: generate_key_insights 返回的洞察字典
    :return: 格式化的文本字符串
    """
    lines = []
    
    # 数据概览
    summary = insights.get('summary', {})
    lines.append("="*60)
    lines.append("数据洞察摘要")
    lines.append("="*60)
    lines.append("")
    
    # 日期范围
    date_range = summary.get('date_range', {})
    if date_range.get('start') and date_range.get('end'):
        lines.append(f"分析周期: {date_range['start']} 至 {date_range['end']}")
        lines.append(f"数据记录数: {summary.get('total_records', 0)} 条")
        lines.append("")
    
    # 关键指标
    lines.append("【关键指标概览】")
    lines.append(f"  总销售额: CNY {summary.get('total_sales', 0):,}")
    lines.append(f"  总利润: CNY {summary.get('total_profit', 0):,}")
    lines.append(f"  平均利润率: {summary.get('avg_margin', 0):.2f}%")
    lines.append(f"  总销量: {summary.get('total_quantity', 0)} 件")
    if summary.get('avg_sales_per_day', 0) > 0:
        lines.append(f"  日均销售额: CNY {summary.get('avg_sales_per_day', 0):,.0f}")
    lines.append("")
    
    # 关键发现
    key_findings = insights.get('key_findings', [])
    if key_findings:
        lines.append("【关键发现】")
        for i, finding in enumerate(key_findings, 1):
            lines.append(f"  {i}. {finding}")
        lines.append("")
    
    # 机会点
    opportunities = insights.get('opportunities', [])
    if opportunities:
        lines.append("【增长机会】")
        for i, opp in enumerate(opportunities, 1):
            lines.append(f"  {i}. {opp}")
        lines.append("")
    
    # 警告提示
    warnings = insights.get('warnings', [])
    if warnings:
        lines.append("【需关注的问题】")
        for i, warning in enumerate(warnings, 1):
            lines.append(f"  {i}. {warning}")
        lines.append("")
    
    # 建议
    recommendations = insights.get('recommendations', [])
    if recommendations:
        lines.append("【行动建议】")
        for i, rec in enumerate(recommendations, 1):
            lines.append(f"  {i}. {rec}")
        lines.append("")
    
    return "\n".join(lines)


def print_insights_report(df: pd.DataFrame) -> Dict[str, Any]:
    """
    打印洞察报告
    
    功能说明：
    - 生成并打印完整的数据洞察报告
    - 同时返回洞察数据供程序使用
    
    参数：
    :param df: 输入的数据框
    :return: 洞察数据字典
    """
    print("\n" + "="*60)
    print("数据结论与洞察")
    print("="*60)
    
    # 生成洞察
    insights = generate_key_insights(df)
    
    # 打印格式化的洞察
    formatted = format_insights_for_report(insights)
    print(formatted)
    
    return insights


# ==================== 模块功能说明 ====================
"""
数据洞察模块 (insights.py) 功能总览：

1. 汇总指标函数
   - get_summary_metrics(): 获取关键汇总指标

2. 洞察生成函数
   - generate_key_insights(): 生成关键业务洞察
   - format_insights_for_report(): 格式化洞察为报告文本

3. 报告输出函数
   - print_insights_report(): 打印完整的洞察报告

洞察生成的业务逻辑：

销售表现洞察：
- 基于总销售额、总利润、平均利润率
- 评估整体业务健康度
- 识别异常值和趋势

产品类别洞察：
- 分析各类别的销售额贡献
- 识别核心品类和边缘品类
- 评估产品组合的健康度
- 检查是否存在过度依赖

利润率洞察：
- 分析各类别的利润率差异
- 识别高盈利和低盈利品类
- 提供成本优化建议

成本效率洞察：
- 计算成本占销售额比例
- 评估成本控制效果
- 识别成本优化机会

洞察与建议的区别：

关键发现 (Key Findings)：
- 是什么：数据中客观存在的事实
- 例如："电子产品贡献了54%的销售额"

机会点 (Opportunities)：
- 可能的增长方向
- 例如："家居用品销售额相对较低，存在增长机会"

警告 (Warnings)：
- 需要关注的风险或问题
- 例如："过度依赖单一品类，存在风险"

建议 (Recommendations)：
- 可执行的行动方案
- 例如："建议优化产品组合，降低对单一品类的依赖"

使用建议：
- 探索阶段：先看关键发现了解数据
- 决策阶段：关注机会点和警告
- 行动阶段：执行建议中的措施
- 定期生成洞察报告，监控业务变化
"""
