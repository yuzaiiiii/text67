# -*- coding: utf-8 -*-
"""
数据分析模块 - 简化版

包含：统计分析、类别分析、相关性分析、时间序列分析、数据洞察
"""

import pandas as pd
import numpy as np


def basic_stats(df):
    """
    基本统计分析：描述性统计和最值分析
    """
    print("\n" + "=" * 50)
    print("【基本统计分析】")
    print("=" * 50)
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    print("\n数值字段描述性统计:")
    stats = df[numeric_cols].describe().round(2)
    print(stats.to_string())
    
    print("\n各字段最值:")
    for col in numeric_cols:
        max_val = df[col].max()
        min_val = df[col].min()
        max_row = df[df[col] == max_val].iloc[0]
        min_row = df[df[col] == min_val].iloc[0]
        
        print(f"\n{col}:")
        print(f"  最大值: {max_val:.2f} (日期: {max_row.get('日期', 'N/A')}, 产品类别: {max_row.get('产品类别', 'N/A')})")
        print(f"  最小值: {min_val:.2f} (日期: {min_row.get('日期', 'N/A')}, 产品类别: {min_row.get('产品类别', 'N/A')})")
    
    return stats


def category_analysis(df):
    """
    产品类别分析：按类别分组统计
    """
    print("\n" + "=" * 50)
    print("【产品类别分析】")
    print("=" * 50)
    
    if '产品类别' not in df.columns:
        print("警告: 没有产品类别列")
        return None
    
    agg_cols = ['销售额', '销量', '成本']
    if '利润' in df.columns:
        agg_cols.append('利润')
    if '利润率' in df.columns:
        agg_cols.append('利润率')
    
    available_cols = [c for c in agg_cols if c in df.columns]
    
    grouped = df.groupby('产品类别')[available_cols].agg(['sum', 'mean', 'count'])
    grouped.columns = ['_'.join(col) for col in grouped.columns]
    
    print("\n各产品类别汇总统计:")
    print(grouped.to_string())
    
    if '销售额' in df.columns:
        sales_rank = df.groupby('产品类别')['销售额'].sum().sort_values(ascending=False)
        print(f"\n销售额排名:\n{sales_rank.to_string()}")
        
        top = sales_rank.index[0]
        bottom = sales_rank.index[-1]
        print(f"\n关键洞察:")
        print(f"  - 销售额最高的类别: {top} (CNY {sales_rank[top]:,})")
        print(f"  - 销售额最低的类别: {bottom} (CNY {sales_rank[bottom]:,})")
    
    return grouped


def correlation_analysis(df, threshold=0.7):
    """
    相关性分析：计算相关性矩阵和高度相关变量对
    """
    print("\n" + "=" * 50)
    print("【相关性分析】")
    print("=" * 50)
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) < 2:
        print("数值列不足，无法进行相关性分析")
        return None, []
    
    corr_matrix = df[numeric_cols].corr().round(3)
    print(f"\n相关性矩阵:\n{corr_matrix.to_string()}")
    
    high_corr = []
    for i, col1 in enumerate(corr_matrix.columns):
        for j, col2 in enumerate(corr_matrix.columns[i+1:], i+1):
            corr = corr_matrix.iloc[i, j]
            if abs(corr) > threshold:
                if abs(corr) >= 0.9:
                    strength = "极强"
                elif abs(corr) >= 0.7:
                    strength = "强"
                elif abs(corr) >= 0.5:
                    strength = "中等"
                else:
                    strength = "弱"
                
                direction = "正" if corr > 0 else "负"
                high_corr.append({
                    'col1': col1,
                    'col2': col2,
                    'correlation': corr,
                    'strength': strength,
                    'direction': direction
                })
    
    if high_corr:
        print(f"\n高度相关变量对 (|相关系数| > {threshold}):")
        for item in high_corr:
            print(f"  {item['col1']} 与 {item['col2']}: 相关系数 = {item['correlation']} ({item['strength']}{item['direction']}相关)")
    else:
        print(f"\n未发现高度相关变量 (阈值: {threshold})")
    
    return corr_matrix, high_corr


def time_series_analysis(df, date_col='日期', value_col='销售额'):
    """
    时间序列分析：每日趋势和增长率
    """
    print("\n" + "=" * 50)
    print("【时间序列分析】")
    print("=" * 50)
    
    if date_col not in df.columns:
        print("警告: 没有日期列")
        return None
    
    df_sorted = df.sort_values(by=date_col).reset_index(drop=True)
    
    print(f"\n每日{value_col}趋势:")
    trend_cols = [c for c in [value_col, '销量', '利润'] if c in df_sorted.columns]
    if date_col in df_sorted.columns:
        df_display = df_sorted[[date_col] + trend_cols].copy()
        if '日期' in df_display.columns:
            df_display['日期'] = df_display['日期'].astype(str).str.split(' ').str[0]
        print(df_display.to_string(index=False))
    
    if value_col in df_sorted.columns:
        df_sorted[f'{value_col}环比'] = df_sorted[value_col].pct_change() * 100
        
        print(f"\n{value_col}日环比变化:")
        if '日期' in df_sorted.columns:
            growth_df = df_sorted[[date_col, value_col, f'{value_col}环比']].copy()
            growth_df['日期'] = growth_df['日期'].astype(str).str.split(' ').str[0]
            print(growth_df.round(2).to_string(index=False, na_rep='--'))
        
        mean_val = df_sorted[value_col].mean()
        max_idx = df_sorted[value_col].idxmax()
        min_idx = df_sorted[value_col].idxmin()
        
        print(f"\n关键节点分析:")
        print(f"  销售高峰: {str(df_sorted.loc[max_idx, date_col]).split(' ')[0]}, {value_col}: {df_sorted.loc[max_idx, value_col]:,.1f} (是均值的 {df_sorted.loc[max_idx, value_col]/mean_val:.2f} 倍)")
        print(f"  销售低谷: {str(df_sorted.loc[min_idx, date_col]).split(' ')[0]}, {value_col}: {df_sorted.loc[min_idx, value_col]:,.1f} (是均值的 {df_sorted.loc[min_idx, value_col]/mean_val:.2f} 倍)")
        
        pct_col = f'{value_col}环比'
        valid_pct = df_sorted[~df_sorted[pct_col].isna()][pct_col]
        if len(valid_pct) > 0:
            max_growth_idx = valid_pct.idxmax()
            max_drop_idx = valid_pct.idxmin()
            print(f"\n增长率洞察:")
            print(f"  最大增长日: {str(df_sorted.loc[max_growth_idx, date_col]).split(' ')[0]}, 增长率: {valid_pct.loc[max_growth_idx]:.2f}%")
            print(f"  最大下滑日: {str(df_sorted.loc[max_drop_idx, date_col]).split(' ')[0]}, 增长率: {valid_pct.loc[max_drop_idx]:.2f}%")
    
    return df_sorted


def generate_insights(df):
    """
    生成数据洞察和业务建议
    """
    print("\n" + "=" * 50)
    print("【数据洞察与建议】")
    print("=" * 50)
    
    insights = {}
    
    required_cols = ['销售额', '利润', '利润率', '销量', '产品类别', '日期']
    missing = [c for c in required_cols if c not in df.columns]
    
    if missing:
        print(f"警告: 缺少以下列，部分洞察可能无法生成: {missing}")
    
    print("\n" + "-" * 40)
    print("数据洞察摘要")
    print("-" * 40)
    
    if '日期' in df.columns:
        min_date = str(df['日期'].min()).split(' ')[0]
        max_date = str(df['日期'].max()).split(' ')[0]
        print(f"\n分析周期: {min_date} 至 {max_date}")
    print(f"数据记录数: {len(df)} 条")
    
    print("\n【关键指标概览】")
    if '销售额' in df.columns:
        total_sales = df['销售额'].sum()
        daily_avg = df['销售额'].mean()
        insights['总销售额'] = total_sales
        insights['日均销售额'] = daily_avg
        print(f"  总销售额: CNY {total_sales:,}")
        print(f"  日均销售额: CNY {daily_avg:,.0f}")
    
    if '利润' in df.columns:
        total_profit = df['利润'].sum()
        insights['总利润'] = total_profit
        print(f"  总利润: CNY {total_profit:,}")
    
    if '利润率' in df.columns:
        avg_margin = df['利润率'].mean()
        insights['平均利润率'] = avg_margin
        print(f"  平均利润率: {avg_margin:.2f}%")
    
    if '销量' in df.columns:
        total_quantity = df['销量'].sum()
        insights['总销量'] = total_quantity
        print(f"  总销量: {total_quantity} 件")
    
    print("\n【关键发现】")
    key_findings = []
    
    if '产品类别' in df.columns and '销售额' in df.columns:
        category_sales = df.groupby('产品类别')['销售额'].sum()
        top_cat = category_sales.idxmax()
        top_sales = category_sales.max()
        total_sales = category_sales.sum()
        top_pct = (top_sales / total_sales) * 100
        
        key_findings.append(f"销售额最高的产品类别是'{top_cat}'，贡献 CNY {top_sales:,}，占总销售额的 {top_pct:.1f}%")
        
        if top_pct > 50:
            key_findings.append(f"'{top_cat}' 类别贡献了超过一半的销售额，存在过度依赖单一品类的风险")
    
    if '利润率' in df.columns and '产品类别' in df.columns:
        category_margin = df.groupby('产品类别')['利润率'].mean()
        high_margin_cat = category_margin.idxmax()
        high_margin = category_margin.max()
        
        key_findings.append(f"'{high_margin_cat}' 类别利润率最高（{high_margin:.2f}%），是高盈利品类，建议优先发展")
    
    if '单价' in df.columns and '销量' in df.columns:
        high_price_sales = df[df['单价'] > df['单价'].median()]['销量'].sum()
        low_price_sales = df[df['单价'] <= df['单价'].median()]['销量'].sum()
        
        if low_price_sales > high_price_sales:
            key_findings.append("高单价产品的销量明显低于低单价产品，符合价格需求曲线规律")
    
    for i, finding in enumerate(key_findings, 1):
        print(f"  {i}. {finding}")
    
    print("\n【增长机会】")
    opportunities = []
    
    if '产品类别' in df.columns and '销售额' in df.columns:
        category_sales = df.groupby('产品类别')['销售额'].sum()
        low_cat = category_sales.idxmin()
        low_sales = category_sales.min()
        
        opportunities.append(f"'{low_cat}' 类别销售额相对较低（CNY {low_sales:,}），存在增长机会，可以考虑加强营销或调整策略")
    
    for i, opp in enumerate(opportunities, 1):
        print(f"  {i}. {opp}")
    
    print("\n【需关注的问题】")
    warnings = []
    
    if '产品类别' in df.columns and '销售额' in df.columns:
        category_sales = df.groupby('产品类别')['销售额'].sum()
        top_pct = (category_sales.max() / category_sales.sum()) * 100
        
        if top_pct > 50:
            warnings.append(f"'{category_sales.idxmax()}' 类别贡献了超过一半的销售额，存在过度依赖单一品类的风险，建议优化产品组合")
    
    if '利润率' in df.columns:
        low_margin_rows = df[df['利润率'] < 40]
        if len(low_margin_rows) > 0:
            warnings.append(f"有 {len(low_margin_rows)} 条记录利润率低于40%，建议分析原因并优化成本结构")
    
    if warnings:
        for i, warning in enumerate(warnings, 1):
            print(f"  {i}. {warning}")
    else:
        print("  暂无需要特别关注的问题")
    
    print("\n【行动建议】")
    recommendations = []
    
    if warnings:
        recommendations.append("建议优先关注警告中提到的问题，特别是过度依赖单一品类和低利润率问题")
    
    if opportunities:
        recommendations.append("建议抓住机会点，加强低销售品类的市场推广")
    
    if '利润率' in df.columns:
        recommendations.append("建议持续监控利润率指标，优化成本结构")
    
    for i, rec in enumerate(recommendations, 1):
        print(f"  {i}. {rec}")
    
    insights['key_findings'] = key_findings
    insights['opportunities'] = opportunities
    insights['warnings'] = warnings
    insights['recommendations'] = recommendations
    
    return insights


def run_all_analysis(df):
    """
    一站式运行所有分析
    """
    results = {}
    
    results['basic_stats'] = basic_stats(df)
    results['category'] = category_analysis(df)
    results['correlation_matrix'], results['high_corr'] = correlation_analysis(df)
    results['time_series'] = time_series_analysis(df)
    results['insights'] = generate_insights(df)
    
    return results
