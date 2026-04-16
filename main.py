# -*- coding: utf-8 -*-
"""
主执行脚本 (Main Execution Script)

职责：
- 整合所有模块，执行完整的数据分析流程
- 协调各模块之间的数据流转
- 提供统一的执行入口
- 处理异常和错误

流程说明：
1. 数据加载与清洗 → data_loader.py
2. 数据转换与特征工程 → transformer.py
3. 数据分析 → analyzer 包
4. 可视化展示 → visualization.py
5. 数据持久化 → exporter 包

与其他模块的关系：
- 上游：用户调用
- 下游：所有功能模块
"""

import os
import sys
from datetime import datetime

# 确保当前目录在Python路径中
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# 导入各模块
from config import OUTPUT_DIR

# 数据加载与清洗
from data_loader import load_and_clean_data

# 数据转换与特征工程
from transformer import (
    convert_date_types,
    calculate_derived_features,
    apply_full_transformation_pipeline
)

# 数据分析
from analyzer.basic_stats import print_basic_stats_report
from analyzer.category_analyzer import print_category_analysis_report
from analyzer.correlation_analyzer import print_correlation_report
from analyzer.time_series_analyzer import print_time_series_report
from analyzer.insights import print_insights_report, generate_key_insights

# 可视化
from visualization import generate_all_charts

# 数据持久化
from exporter.data_exporter import (
    save_processed_data,
    ensure_output_directory
)
from exporter.report_generator import (
    generate_analysis_report,
    save_report_to_file
)


def print_header(title: str = "销售数据分析系统"):
    """
    打印程序头部信息
    
    参数：
    :param title: 程序标题
    """
    print("\n" + "="*70)
    print(f"{title:^70}")
    print("="*70)
    print(f"工作目录: {current_dir}")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)


def print_footer():
    """
    打印程序尾部信息
    """
    print("\n" + "="*70)
    print("数据分析流程完成！")
    print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)


def print_section_header(section_name: str, step_num: int = None):
    """
    打印分段头部
    
    参数：
    :param section_name: 分段名称
    :param step_num: 步骤编号
    """
    print("\n" + "-"*70)
    if step_num:
        print(f"【步骤 {step_num}】{section_name}")
    else:
        print(f"【{section_name}】")
    print("-"*70)


def main():
    """
    主函数：执行完整的数据分析流程
    
    流程：
    1. 数据加载与清洗
    2. 数据转换与特征工程
    3. 核心数据分析
    4. 可视化展示
    5. 结果输出与持久化
    """
    # ========== 初始化 ==========
    print_header()
    
    # 确保输出目录存在
    output_dir = os.path.join(current_dir, OUTPUT_DIR)
    ensure_output_directory(output_dir)
    
    # 数据文件路径
    data_file = os.path.join(current_dir, 'data.csv')
    
    # 检查数据文件是否存在
    if not os.path.exists(data_file):
        print(f"\n错误: 数据文件不存在: {data_file}")
        print("请确保 data.csv 文件位于当前目录下")
        return
    
    # ========== 步骤1: 数据加载与清洗 ==========
    print_section_header("数据加载与清洗", 1)
    
    try:
        # 使用一站式加载和清洗函数
        df, load_result = load_and_clean_data(data_file)
        
        if df is None or not load_result.get('success'):
            print("\n错误: 数据加载和清洗失败")
            return
        
        print(f"\n数据加载成功，共 {len(df)} 条记录")
        
    except Exception as e:
        print(f"\n数据加载阶段出错: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # ========== 步骤2: 数据转换与特征工程 ==========
    print_section_header("数据转换与特征工程", 2)
    
    try:
        # 应用完整的数据转换流水线
        df_transformed = apply_full_transformation_pipeline(df)
        
        print("\n数据转换完成！")
        print(f"新增字段: 利润、利润率、单价、销售额环比、销售额累计")
        
        # 显示转换后的数据预览
        print("\n转换后的数据预览（前5行）:")
        print(df_transformed.head().to_string())
        
    except Exception as e:
        print(f"\n数据转换阶段出错: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # ========== 步骤3: 核心数据分析 ==========
    print_section_header("核心数据分析", 3)
    
    analysis_results = {}
    
    try:
        # 3.1 基本统计分析
        print_section_header("基本统计分析")
        basic_stats = print_basic_stats_report(df_transformed)
        analysis_results['basic_stats'] = basic_stats
        
        # 3.2 产品类别分析
        print_section_header("产品类别分析")
        category_stats = print_category_analysis_report(df_transformed)
        analysis_results['category_stats'] = category_stats
        
        # 3.3 相关性分析
        print_section_header("相关性分析")
        corr_matrix, high_corr_pairs = print_correlation_report(df_transformed)
        analysis_results['correlation'] = corr_matrix
        analysis_results['high_corr_pairs'] = high_corr_pairs
        
        # 3.4 时间序列分析
        print_section_header("时间序列分析")
        time_series_result = print_time_series_report(df_transformed)
        analysis_results['time_series'] = time_series_result
        
        # 3.5 数据洞察
        print_section_header("数据洞察与建议")
        insights = print_insights_report(df_transformed)
        analysis_results['insights'] = insights
        
    except Exception as e:
        print(f"\n数据分析阶段出错: {e}")
        import traceback
        traceback.print_exc()
    
    # ========== 步骤4: 可视化展示 ==========
    print_section_header("可视化展示", 4)
    
    # 初始化图表路径变量，避免作用域问题
    chart_paths = None
    
    try:
        # 生成所有图表
        print("\n正在生成可视化图表...")
        
        # 设置是否显示图表（在非交互式环境中建议设为 False）
        show_plots = False  # 改为 True 可以在运行时显示图表窗口
        
        chart_paths = generate_all_charts(
            df_transformed,
            output_dir=output_dir,
            show_plots=show_plots
        )
        
        if chart_paths:
            print(f"\n已生成 {len(chart_paths)} 个图表:")
            for chart_name, chart_path in chart_paths.items():
                print(f"  - {chart_name}: {chart_path}")
                
    except Exception as e:
        print(f"\n可视化生成阶段出错: {e}")
        import traceback
        traceback.print_exc()
    
    # ========== 步骤5: 结果输出与持久化 ==========
    print_section_header("结果输出与持久化", 5)
    
    try:
        # 5.1 保存处理后的数据
        print("\n保存处理后的数据...")
        data_path = save_processed_data(
            df_transformed,
            output_dir=output_dir,
            filename='processed_data'
        )
        if data_path:
            print(f"处理后的数据已保存至: {data_path}")
        
        # 5.2 生成并保存分析报告
        print("\n生成分析报告...")
        report_content = generate_analysis_report(
            df_transformed,
            analysis_results=analysis_results,
            report_title="销售数据分析报告"
        )
        
        report_path = os.path.join(output_dir, 'analysis_report.txt')
        if save_report_to_file(report_content, report_path):
            print(f"详细分析报告已保存至: {report_path}")
        
        # 5.3 生成精简版报告摘要
        print("\n生成报告摘要...")
        from exporter.report_generator import create_report_summary
        summary_content = create_report_summary(df_transformed, analysis_results)
        
        summary_path = os.path.join(output_dir, 'analysis_summary.txt')
        if save_report_to_file(summary_content, summary_path):
            print(f"报告摘要已保存至: {summary_path}")
        
        # 5.4 显示输出文件汇总
        print("\n" + "-"*70)
        print("【输出文件汇总】")
        print("-"*70)
        
        output_files = {
            '处理后的数据': data_path,
            '详细分析报告': report_path,
            '报告摘要': summary_path,
        }
        
        # 添加图表文件
        if chart_paths:
            for chart_name, chart_path in chart_paths.items():
                output_files[f'图表 - {chart_name}'] = chart_path
        
        for desc, path in output_files.items():
            if path:
                print(f"  ✓ {desc}:")
                print(f"    {path}")
        
    except Exception as e:
        print(f"\n结果输出阶段出错: {e}")
        import traceback
        traceback.print_exc()
    
    # ========== 完成 ==========
    print_footer()
    
    # 返回处理后的数据，便于交互式使用
    return df_transformed, analysis_results


if __name__ == "__main__":
    # 执行主流程
    result = main()
    
    # 如果是交互式运行，可以通过 result 访问数据
    if result:
        df_final, analysis = result
        print(f"\n提示: 可以通过 df_final 访问处理后的数据，通过 analysis 访问分析结果")
