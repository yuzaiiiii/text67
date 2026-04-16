import matplotlib
matplotlib.use('Agg')

from data_processor import DataProcessor
from visualizer import ChartVisualizer
from config import CHARTS

def print_header(title, step=None):
    print("\n" + "=" * 60)
    if step:
        print(f"【第{step}步】{title}")
    else:
        print(title)
    print("=" * 60)

def print_subtitle(title):
    print("\n" + "-" * 60)
    print(f" {title}")
    print("-" * 60)

def main():
    print_header("数据分析全流程启动")
    
    print("\n阶段一：数据准备")
    print("=" * 60)
    
    print_header("数据读取与清洗", step=1)
    
    processor = DataProcessor()
    processor.load_data()
    
    print_subtitle("数据预览")
    print(f"  数据行数: {len(processor.get_dataframe())}")
    print(f"  数据列数: {len(processor.get_dataframe().columns)}")
    print(f"\n{processor.get_dataframe().head()}")
    
    processor.clean_data()
    
    print("\n阶段二：数据分析")
    print("=" * 60)
    
    print_header("核心分析", step=2)
    
    print_subtitle("基础统计")
    basic_stats = processor.run_basic_analysis()
    print(basic_stats)
    
    print_subtitle("类别汇总分析")
    category_stats = processor.run_category_analysis()
    print(category_stats)
    
    print_subtitle("相关性分析")
    corr_matrix = processor.run_correlation_analysis()
    print(corr_matrix)
    
    print_subtitle("趋势分析")
    trend_data = processor.run_trend_analysis()
    for key, value in trend_data.items():
        print(f"\n  {key}:")
        if isinstance(value, dict):
            for k, v in value.items():
                print(f"    {k}: {v}")
    
    print_subtitle("分析结果摘要")
    processor.print_summary()
    
    print("\n阶段三：可视化展示")
    print("=" * 60)
    
    print_header("生成图表", step=3)
    
    visualizer = ChartVisualizer(processor.get_dataframe())
    saved_charts = visualizer.generate_all_charts(CHARTS)
    
    print_subtitle("已生成的图表")
    for i, chart in enumerate(saved_charts, 1):
        print(f"  {i}. {chart}")
    
    print("\n阶段四：结果输出")
    print("=" * 60)
    
    print_header("分析结论", step=4)
    
    results = processor.get_results()
    
    if '趋势数据' in results:
        t = results['趋势数据']
        print(f"""
  【数据概览】
    日期范围: {t['日期范围']['开始']} 至 {t['日期范围']['结束']}
    总销售额: {t['汇总']['总销售额']:,.0f} 元
    总销量: {t['汇总']['总销量']} 件
    总利润: {t['汇总']['总利润']:,.0f} 元
    平均毛利率: {t['均值']['平均毛利率']}%
""")
    
    if '类别汇总' in results:
        c = results['类别汇总']
        print(f"""
  【类别排名】
    销售额最高: {c['销售额最高']['类别']} ({c['销售额最高']['值']:,.0f}元)
    销量最高: {c['销量最高']['类别']} ({c['销量最高']['值']}件)
    利润率最高: {c['利润率最高']['类别']} ({c['利润率最高']['值']}%)
""")
    
    if '相关性解读' in results:
        r = results['相关性解读']
        print(f"""
  【相关性分析】
    销售额与销量: {r['销售额与销量']['系数']:.4f} ({r['销售额与销量']['解读']})
    销售额与利润: {r['销售额与利润']['系数']:.4f} ({r['销售额与利润']['解读']})
""")
    
    print_subtitle("输出文件清单")
    print("""
  项目文件结构:
  ├── main.py              # 主程序入口
  ├── config.py            # 配置文件
  ├── data_processor.py    # 数据处理模块（读取+清洗+分析）
  ├── visualizer.py        # 可视化模块
  └── 输出图表:
""")
    for chart in CHARTS:
        print(f"      ├── {chart['filename']}")
    
    print("\n" + "=" * 60)
    print("数据分析全流程完成!")
    print("=" * 60)

if __name__ == "__main__":
    main()
