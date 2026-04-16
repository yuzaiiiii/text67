# -*- coding: utf-8 -*-
"""
主执行脚本 - 简化版

销售数据分析系统
技术栈: pandas + matplotlib

功能：
1. 数据读取与清洗
2. 特征工程
3. 数据分析（统计、类别、相关性、时间序列、洞察）
4. 可视化（柱状图、折线图、饼图）
5. 数据持久化
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime


def load_and_clean_data(file_path, encoding='utf-8-sig'):
    """
    加载并清洗数据
    """
    print("\n" + "=" * 50)
    print("【数据加载与清洗】")
    print("=" * 50)
    
    if not os.path.exists(file_path):
        print(f"错误: 文件不存在: {file_path}")
        return None
    
    # 读取数据
    df = pd.read_csv(file_path, encoding=encoding)
    print(f"加载成功: {len(df)} 条记录, {len(df.columns)} 个字段")
    
    # 检查缺失值
    missing = df.isnull().sum().sum()
    if missing > 0:
        print(f"发现 {missing} 个缺失值，已删除")
        df = df.dropna()
    else:
        print("未发现缺失值")
    
    # 检查重复值
    duplicates = df.duplicated().sum()
    if duplicates > 0:
        print(f"发现 {duplicates} 条重复记录，已删除")
        df = df.drop_duplicates()
    else:
        print("未发现重复值")
    
    return df


def feature_engineering(df):
    """
    特征工程：计算衍生字段
    """
    print("\n" + "=" * 50)
    print("【特征工程】")
    print("=" * 50)
    
    df = df.copy()
    
    # 日期转换
    if '日期' in df.columns:
        df['日期'] = pd.to_datetime(df['日期'], errors='coerce')
    
    # 计算利润、利润率、单价
    required = ['销售额', '销量', '成本']
    if all(col in df.columns for col in required):
        df['利润'] = df['销售额'] - df['成本']
        df['利润率'] = np.where(
            df['销售额'] != 0,
            (df['利润'] / df['销售额']) * 100,
            0
        )
        df['单价'] = np.where(
            df['销量'] != 0,
            df['销售额'] / df['销量'],
            0
        )
        print("计算衍生字段: 利润、利润率、单价")
    
    # 计算环比和累计
    if '日期' in df.columns and '销售额' in df.columns:
        df = df.sort_values(by='日期').reset_index(drop=True)
        df['销售额环比'] = df['销售额'].pct_change() * 100
        df['销售额累计'] = df['销售额'].cumsum()
        print("计算时间序列特征: 销售额环比、销售额累计")
    
    print(f"\n特征工程完成，新增字段: {[c for c in df.columns if c not in ['日期', '产品类别', '销售额', '销量', '成本']]}")
    
    return df


def run_analysis(df):
    """
    执行所有分析
    """
    from analysis import run_all_analysis
    return run_all_analysis(df)


def generate_visualizations(df, output_dir='output', show=False):
    """
    生成可视化图表
    """
    from visualization import generate_all_charts
    return generate_all_charts(df, output_dir, show)


def save_results(df, analysis_results, output_dir='output'):
    """
    保存结果
    """
    from exporter import save_data, generate_report, save_report, generate_summary
    
    print("\n" + "=" * 50)
    print("【结果输出】")
    print("=" * 50)
    
    output_files = {}
    
    # 保存数据
    print("\n保存处理后的数据...")
    data_path = save_data(df, output_dir, 'processed_data')
    if data_path:
        output_files['处理后的数据'] = data_path
    
    # 生成并保存完整报告
    print("\n生成分析报告...")
    report = generate_report(df, analysis_results)
    report_path = save_report(report, output_dir, 'analysis_report')
    if report_path:
        output_files['详细分析报告'] = report_path
    
    # 生成并保存摘要
    print("\n生成报告摘要...")
    summary = generate_summary(df, analysis_results)
    summary_path = save_report(summary, output_dir, 'analysis_summary')
    if summary_path:
        output_files['报告摘要'] = summary_path
    
    return output_files


def main():
    """
    主函数
    """
    print("\n" + "=" * 60)
    print("销售数据分析系统".center(60))
    print("=" * 60)
    print(f"工作目录: {os.getcwd()}")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # 配置
    data_file = 'data.csv'
    output_dir = 'output'
    
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 步骤1: 数据加载与清洗
    df = load_and_clean_data(data_file)
    if df is None:
        return
    
    # 步骤2: 特征工程
    df = feature_engineering(df)
    
    # 显示数据预览
    print("\n数据预览（前5行）:")
    print(df.head().to_string())
    
    # 步骤3: 数据分析
    analysis_results = run_analysis(df)
    
    # 步骤4: 可视化
    chart_paths = generate_visualizations(df, output_dir, show=False)
    
    # 步骤5: 结果保存
    output_files = save_results(df, analysis_results, output_dir)
    
    # 显示输出文件汇总
    print("\n" + "-" * 50)
    print("【输出文件汇总】")
    print("-" * 50)
    
    for desc, path in output_files.items():
        print(f"  [OK] {desc}:")
        print(f"    {path}")
    
    if chart_paths:
        print(f"\n  [OK] 图表文件:")
        for name, path in chart_paths.items():
            print(f"    {path}")
    
    print("\n" + "=" * 60)
    print("数据分析完成！".center(60))
    print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    return df, analysis_results


if __name__ == '__main__':
    main()
