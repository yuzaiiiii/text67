import os
import sys

# 确保当前目录在Python路径中
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from data_loader import prepare_data
from analysis import full_analysis
from visualization import generate_all_charts


def main():
    """
    主函数：执行完整的数据分析流程
    """
    print("="*60)
    print("销售数据分析系统")
    print("="*60)
    print(f"工作目录: {current_dir}")
    print(f"开始时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 1. 数据文件路径
    data_file = os.path.join(current_dir, 'data.csv')
    
    # 检查数据文件是否存在
    if not os.path.exists(data_file):
        print(f"错误: 数据文件不存在 {data_file}")
        return
    
    # 2. 数据加载与清洗
    print("\n" + "="*60)
    print("第一步：数据加载与清洗")
    print("="*60)
    
    try:
        df = prepare_data(data_file)
        print("\n数据预览:")
        print(df.to_string())
        
        print("\n数据信息:")
        print(f"数据形状: {df.shape}")
        print(f"数据列: {list(df.columns)}")
        print(f"数据类型:\n{df.dtypes}")
        
    except Exception as e:
        print(f"数据加载失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 3. 数据分析
    print("\n" + "="*60)
    print("第二步：核心数据分析")
    print("="*60)
    
    try:
        analysis_results = full_analysis(df)
    except Exception as e:
        print(f"数据分析失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 4. 可视化展示
    print("\n" + "="*60)
    print("第三步：可视化展示")
    print("="*60)
    
    try:
        # 创建输出目录
        output_dir = os.path.join(current_dir, 'output')
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"创建输出目录: {output_dir}")
        
        # 生成所有图表
        generate_all_charts(df, output_dir)
        
    except Exception as e:
        print(f"可视化生成失败: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 5. 结果输出
    print("\n" + "="*60)
    print("第四步：结果输出")
    print("="*60)
    
    try:
        # 保存处理后的数据
        output_data_path = os.path.join(output_dir, 'processed_data.csv')
        df.to_csv(output_data_path, index=False, encoding='utf-8-sig')
        print(f"\n处理后的数据已保存至: {output_data_path}")
        
        # 保存分析结果摘要
        summary_path = os.path.join(output_dir, 'analysis_summary.txt')
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write("销售数据分析报告摘要\n")
            f.write("="*60 + "\n")
            f.write(f"生成时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # 基本统计
            f.write("一、基本统计数据:\n")
            f.write(f"  总销售额: CNY{df['销售额'].sum():,}\n")
            f.write(f"  总利润: CNY{df['利润'].sum():,}\n")
            f.write(f"  平均利润率: {df['利润率'].mean():.2f}%\n")
            f.write(f"  总销量: {df['销量'].sum()} 件\n")
            f.write(f"  数据记录数: {len(df)} 条\n\n")
            
            # 产品类别分析
            f.write("二、产品类别分析:\n")
            category_sales = df.groupby('产品类别')['销售额'].sum().sort_values(ascending=False)
            for category, sales in category_sales.items():
                f.write(f"  {category}: CNY{sales:,}\n")
            f.write("\n")
            
            # 最佳和最差表现
            f.write("三、关键洞察:\n")
            best_sales = df.loc[df['销售额'].idxmax()]
            worst_sales = df.loc[df['销售额'].idxmin()]
            best_profit = df.loc[df['利润'].idxmax()]
            
            f.write(f"  最高销售额日: {best_sales['日期'].strftime('%Y-%m-%d')} ({best_sales['产品类别']}) - CNY{best_sales['销售额']:,}\n")
            f.write(f"  最低销售额日: {worst_sales['日期'].strftime('%Y-%m-%d')} ({worst_sales['产品类别']}) - CNY{worst_sales['销售额']:,}\n")
            f.write(f"  最高利润日: {best_profit['日期'].strftime('%Y-%m-%d')} ({best_profit['产品类别']}) - CNY{best_profit['利润']:,}\n")
            
        print(f"分析报告摘要已保存至: {summary_path}")
        
        # 完成信息
        print("\n" + "="*60)
        print("数据分析流程完成！")
        print("="*60)
        print(f"结束时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"\n生成的文件:")
        print(f"  - 处理后的数据: {output_data_path}")
        print(f"  - 分析报告摘要: {summary_path}")
        print(f"  - 可视化图表: {output_dir}/ 目录下")
        
    except Exception as e:
        print(f"结果输出失败: {e}")
        import traceback
        traceback.print_exc()
        return


if __name__ == "__main__":
    import pandas as pd
    main()