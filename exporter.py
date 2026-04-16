# -*- coding: utf-8 -*-
"""
数据导出模块 - 简化版

包含：数据保存、报告生成
"""

import pandas as pd
import os
from datetime import datetime


def ensure_output_dir(output_dir='output'):
    """确保输出目录存在"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    return output_dir


def save_data(df, output_dir='output', filename='processed_data', encoding='utf-8-sig'):
    """
    保存数据到CSV
    """
    ensure_output_dir(output_dir)
    filepath = os.path.join(output_dir, f"{filename}.csv")
    
    try:
        df.to_csv(filepath, index=False, encoding=encoding)
        print(f"数据已保存至: {filepath}")
        return filepath
    except Exception as e:
        print(f"保存数据失败: {e}")
        return None


def generate_report(df, analysis_results=None, title="销售数据分析报告"):
    """
    生成分析报告文本
    """
    lines = []
    
    lines.append("=" * 70)
    lines.append(f"{title:^70}")
    lines.append("=" * 70)
    lines.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"数据记录数: {len(df)} 条")
    
    lines.append("\n" + "-" * 70)
    lines.append("【数据概览】")
    lines.append("-" * 70)
    lines.append(f"\n字段列表: {list(df.columns)}")
    lines.append(f"\n前5行数据:\n{df.head().to_string()}")
    
    lines.append("\n" + "-" * 70)
    lines.append("【关键指标】")
    lines.append("-" * 70)
    
    if '销售额' in df.columns:
        total_sales = df['销售额'].sum()
        lines.append(f"  总销售额: CNY {total_sales:,}")
    
    if '利润' in df.columns:
        total_profit = df['利润'].sum()
        lines.append(f"  总利润: CNY {total_profit:,}")
    
    if '利润率' in df.columns:
        avg_margin = df['利润率'].mean()
        lines.append(f"  平均利润率: {avg_margin:.2f}%")
    
    if '销量' in df.columns:
        total_qty = df['销量'].sum()
        lines.append(f"  总销量: {total_qty} 件")
    
    if analysis_results and analysis_results.get('insights'):
        insights = analysis_results['insights']
        
        lines.append("\n" + "-" * 70)
        lines.append("【数据洞察】")
        lines.append("-" * 70)
        
        if insights.get('key_findings'):
            lines.append("\n关键发现:")
            for i, finding in enumerate(insights['key_findings'], 1):
                lines.append(f"  {i}. {finding}")
        
        if insights.get('opportunities'):
            lines.append("\n增长机会:")
            for i, opp in enumerate(insights['opportunities'], 1):
                lines.append(f"  {i}. {opp}")
        
        if insights.get('warnings'):
            lines.append("\n需关注的问题:")
            for i, warning in enumerate(insights['warnings'], 1):
                lines.append(f"  {i}. {warning}")
        
        if insights.get('recommendations'):
            lines.append("\n行动建议:")
            for i, rec in enumerate(insights['recommendations'], 1):
                lines.append(f"  {i}. {rec}")
    
    lines.append("\n" + "=" * 70)
    
    return "\n".join(lines)


def save_report(report_content, output_dir='output', filename='analysis_report'):
    """
    保存报告到文件
    """
    ensure_output_dir(output_dir)
    filepath = os.path.join(output_dir, f"{filename}.txt")
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_content)
        print(f"报告已保存至: {filepath}")
        return filepath
    except Exception as e:
        print(f"保存报告失败: {e}")
        return None


def generate_summary(df, analysis_results=None):
    """
    生成精简版报告摘要
    """
    lines = []
    
    lines.append("=" * 50)
    lines.append("分析报告摘要")
    lines.append("=" * 50)
    
    lines.append(f"\n记录数: {len(df)} 条")
    
    if '日期' in df.columns:
        min_date = str(df['日期'].min()).split(' ')[0]
        max_date = str(df['日期'].max()).split(' ')[0]
        lines.append(f"周期: {min_date} 至 {max_date}")
    
    lines.append("\n【关键指标】")
    if '销售额' in df.columns:
        lines.append(f"  总销售额: CNY {df['销售额'].sum():,}")
    if '利润' in df.columns:
        lines.append(f"  总利润: CNY {df['利润'].sum():,}")
    if '利润率' in df.columns:
        lines.append(f"  平均利润率: {df['利润率'].mean():.2f}%")
    
    if '产品类别' in df.columns and '销售额' in df.columns:
        category_sales = df.groupby('产品类别')['销售额'].sum().sort_values(ascending=False)
        lines.append(f"\n【销售排名 Top 3】")
        for i, (cat, sales) in enumerate(category_sales.head(3).items(), 1):
            lines.append(f"  {i}. {cat}: CNY {sales:,}")
    
    lines.append("\n" + "=" * 50)
    
    return "\n".join(lines)
