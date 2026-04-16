import matplotlib
matplotlib.use('Agg')

from data_loader import DataLoader
from data_cleaner import DataCleaner
from data_analyzer import DataAnalyzer
from visualizer import Visualizer
from config import OUTPUT_FILES

def print_section_header(title, step=None):
    print("\n" + "=" * 60)
    if step:
        print(f"【第{step}步】{title}")
    else:
        print(title)
    print("=" * 60)

def print_section_subtitle(title):
    print("\n" + "-" * 60)
    print(f" {title}")
    print("-" * 60)

def main():
    print_section_header("数据分析全流程启动", step=None)
    
    print("\n阶段一：数据准备")
    print("=" * 60)
    
    print_section_header("数据读取", step=1)
    loader = DataLoader()
    df = loader.load_from_string()
    
    print_section_subtitle("数据基本信息")
    basic_info = loader.get_basic_info()
    print(f"行数: {basic_info['行数']}")
    print(f"列数: {basic_info['列数']}")
    print(f"列名: {', '.join(basic_info['列名'])}")
    
    print_section_subtitle("数据预览 (前5行)")
    print(loader.show_sample(5))
    
    print_section_header("数据清洗", step=2)
    cleaner = DataCleaner(df)
    
    cleaner.convert_dates()
    cleaner.calculate_profit()
    cleaner.check_missing_values()
    cleaner.check_duplicates()
    cleaner.validate_numeric_columns()
    
    print_section_subtitle("数据清洗报告")
    cleaning_report = cleaner.get_cleaning_report()
    for key, value in cleaning_report.items():
        print(f"\n【{key}】")
        if isinstance(value, dict):
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"  {value}")
    
    print_section_subtitle("清洗后的数据类型")
    data_types = cleaner.get_data_types()
    for col, dtype in data_types.items():
        print(f"  {col}: {dtype}")
    
    df_cleaned = cleaner.get_dataframe()
    
    print("\n阶段二：数据分析")
    print("=" * 60)
    
    print_section_header("核心分析", step=3)
    
    analyzer = DataAnalyzer(df_cleaned)
    
    print_section_subtitle("基础统计信息")
    basic_stats = analyzer.basic_statistics()
    print(basic_stats)
    
    print_section_subtitle("各产品类别汇总分析")
    category_stats = analyzer.category_analysis()
    print(category_stats)
    
    print_section_subtitle("相关性分析")
    corr_matrix = analyzer.correlation_analysis()
    print(corr_matrix)
    
    print_section_subtitle("销售趋势分析")
    trend_stats = analyzer.trend_analysis()
    for key, value in trend_stats.items():
        print(f"\n【{key}】")
        if isinstance(value, dict):
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"  {value}")
    
    print_section_subtitle("分析结果摘要")
    analysis_results = analyzer.get_analysis_results()
    for key, value in analysis_results.items():
        print(f"\n{key}:")
        if isinstance(value, dict):
            for k, v in value.items():
                if not isinstance(v, dict):
                    print(f"  {k}: {v}")
    
    print("\n阶段三：可视化展示")
    print("=" * 60)
    
    print_section_header("可视化展示", step=4)
    
    visualizer = Visualizer(df_cleaned)
    saved_charts = visualizer.generate_all_charts()
    
    print_section_subtitle("已生成的图表文件")
    for i, chart in enumerate(saved_charts, 1):
        print(f"  {i}. {chart}")
    
    print("\n阶段四：结果输出")
    print("=" * 60)
    
    print_section_header("结果输出", step=5)
    
    print_section_subtitle("核心分析结论")
    if '趋势分析' in analysis_results:
        trend = analysis_results['趋势分析']
        print(f"1. 数据覆盖期间: {trend['日期范围']['开始日期']} 至 {trend['日期范围']['结束日期']}")
        print(f"2. 总销售额: {trend['汇总数据']['总销售额']:,.0f} 元")
        print(f"3. 总销量: {trend['汇总数据']['总销量']} 件")
        print(f"4. 总利润: {trend['汇总数据']['总利润']:,.0f} 元")
        print(f"5. 平均毛利率: {trend['平均数据']['平均毛利率']:.2f}%")
    
    if '类别分析' in analysis_results:
        cat = analysis_results['类别分析']
        print(f"\n6. 销售额最高的类别: {cat['销售额最高类别']} ({cat['销售额最高值']:,.0f}元)")
        print(f"7. 销量最高的类别: {cat['销量最高类别']} ({cat['销量最高值']}件)")
        print(f"8. 利润率最高的类别: {cat['利润率最高类别']} ({cat['利润率最高值']:.2f}%)")
    
    if '相关性分析' in analysis_results:
        corr = analysis_results['相关性分析']
        print("\n9. 相关性分析结论:")
        print(f"   - 销售额与销量的相关系数: {corr['销售额与销量相关系数']:.4f} ({corr['销售额与销量相关性']})")
        print(f"   - 销售额与利润的相关系数: {corr['销售额与利润相关系数']:.4f} ({corr['销售额与利润相关性']})")
    
    print_section_subtitle("可视化输出文件清单")
    print(f"\n以下图表已单独保存为文件:")
    print(f"  1. 类别销售额对比图: {OUTPUT_FILES['category_sales']}")
    print(f"  2. 销售利润趋势图: {OUTPUT_FILES['trend']}")
    print(f"  3. 销量占比饼图: {OUTPUT_FILES['volume_pie']}")
    print(f"  4. 相关性分析散点图: {OUTPUT_FILES['correlation']}")
    
    print_section_subtitle("最终分析报告")
    print(analyzer.get_summary_report())
    
    print("\n" + "=" * 60)
    print("数据分析全流程完成!")
    print("=" * 60)
    
    print("\n【项目文件结构】")
    print("-" * 60)
    print(f"""
├── main.py              # 主程序入口
├── config.py            # 配置文件（数据、样式、颜色等）
├── data_loader.py       # 数据读取模块
├── data_cleaner.py      # 数据清洗模块
├── data_analyzer.py     # 数据分析模块
├── visualizer.py        # 可视化模块
└── 输出文件:
    ├── {OUTPUT_FILES['category_sales']}
    ├── {OUTPUT_FILES['trend']}
    ├── {OUTPUT_FILES['volume_pie']}
    └── {OUTPUT_FILES['correlation']}
""")

if __name__ == "__main__":
    main()
