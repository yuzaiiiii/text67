import pandas as pd


def basic_statistics(df):
    """
    计算基本统计量
    :param df: DataFrame
    :return: 统计结果字典
    """
    print("\n" + "="*60)
    print("核心统计结果")
    print("="*60)
    
    # 数值列的描述性统计
    numeric_cols = ['销售额', '销量', '成本', '利润', '利润率', '单价']
    desc_stats = df[numeric_cols].describe()
    
    print("\n1. 数值字段描述性统计:")
    print(desc_stats.round(2))
    
    # 各字段的最值
    print("\n2. 各字段最值:")
    for col in numeric_cols:
        max_val = df[col].max()
        min_val = df[col].min()
        max_idx = df[col].idxmax()
        min_idx = df[col].idxmin()
        
        max_date = df.loc[max_idx, '日期'].strftime('%Y-%m-%d')
        min_date = df.loc[min_idx, '日期'].strftime('%Y-%m-%d')
        max_category = df.loc[max_idx, '产品类别']
        min_category = df.loc[min_idx, '产品类别']
        
        print(f"\n{col}:")
        print(f"  最大值: {max_val:.2f} (日期: {max_date}, 产品类别: {max_category})")
        print(f"  最小值: {min_val:.2f} (日期: {min_date}, 产品类别: {min_category})")
    
    return desc_stats


def category_analysis(df):
    """
    按产品类别分析
    :param df: DataFrame
    :return: 类别统计结果
    """
    print("\n" + "="*60)
    print("产品类别分析")
    print("="*60)
    
    # 按产品类别分组统计
    category_stats = df.groupby('产品类别').agg({
        '销售额': ['sum', 'mean', 'count'],
        '销量': ['sum', 'mean'],
        '成本': ['sum', 'mean'],
        '利润': ['sum', 'mean'],
        '利润率': 'mean'
    }).round(2)
    
    category_stats.columns = ['_'.join(col) for col in category_stats.columns]
    
    print("\n1. 各产品类别汇总统计:")
    print(category_stats)
    
    # 销售额排名
    print("\n2. 销售额排名:")
    sales_ranking = df.groupby('产品类别')['销售额'].sum().sort_values(ascending=False)
    print(sales_ranking)
    
    # 利润率排名
    print("\n3. 平均利润率排名:")
    profit_margin_ranking = df.groupby('产品类别')['利润率'].mean().sort_values(ascending=False)
    print(profit_margin_ranking)
    
    return category_stats


def correlation_analysis(df):
    """
    相关性分析
    :param df: DataFrame
    :return: 相关性矩阵
    """
    print("\n" + "="*60)
    print("相关性分析")
    print("="*60)
    
    # 计算相关性矩阵
    numeric_cols = ['销售额', '销量', '成本', '利润', '利润率', '单价']
    corr_matrix = df[numeric_cols].corr()
    
    print("\n相关性矩阵:")
    print(corr_matrix.round(3))
    
    # 找出高度相关的变量对
    print("\n高度相关变量对 (|相关系数| > 0.7):")
    for i in range(len(corr_matrix.columns)):
        for j in range(i+1, len(corr_matrix.columns)):
            col1 = corr_matrix.columns[i]
            col2 = corr_matrix.columns[j]
            corr_val = corr_matrix.iloc[i, j]
            if abs(corr_val) > 0.7:
                print(f"  {col1} 与 {col2}: 相关系数 = {corr_val:.3f}")
    
    return corr_matrix


def time_series_analysis(df):
    """
    时间序列分析
    :param df: DataFrame
    :return: 时间序列统计
    """
    print("\n" + "="*60)
    print("时间序列分析")
    print("="*60)
    
    # 按日期排序
    df_sorted = df.sort_values('日期')
    
    print("\n1. 每日销售趋势:")
    daily_trend = df_sorted[['日期', '销售额', '销量', '利润']].set_index('日期')
    print(daily_trend)
    
    # 计算日环比增长率
    print("\n2. 销售额日环比变化:")
    df_sorted['销售额环比'] = df_sorted['销售额'].pct_change() * 100
    # 只对数值列进行round
    df_display = df_sorted[['日期', '销售额', '销售额环比']].copy()
    df_display['销售额环比'] = df_display['销售额环比'].round(2)
    print(df_display)
    
    return daily_trend


def data_insights(df):
    """
    数据洞察与结论
    :param df: DataFrame
    """
    print("\n" + "="*60)
    print("数据结论与洞察")
    print("="*60)
    
    # 总销售额
    total_sales = df['销售额'].sum()
    total_profit = df['利润'].sum()
    avg_margin = df['利润率'].mean()
    
    # 最佳销售日
    best_sales_day = df.loc[df['销售额'].idxmax()]
    worst_sales_day = df.loc[df['销售额'].idxmin()]
    
    # 最佳产品类别
    best_category = df.groupby('产品类别')['销售额'].sum().idxmax()
    best_category_sales = df.groupby('产品类别')['销售额'].sum().max()
    
    print(f"\n总览:")
    print(f"  总销售额: CNY {total_sales:,}")
    print(f"  总利润: CNY {total_profit:,}")
    print(f"  平均利润率: {avg_margin:.2f}%")
    
    print(f"\n最佳销售表现:")
    print(f"  最高销售额日: {best_sales_day['日期'].strftime('%Y-%m-%d')} ({best_sales_day['产品类别']}) - CNY {best_sales_day['销售额']:,}")
    print(f"  最低销售额日: {worst_sales_day['日期'].strftime('%Y-%m-%d')} ({worst_sales_day['产品类别']}) - CNY {worst_sales_day['销售额']:,}")
    print(f"  最畅销产品类别: {best_category} (总销售额: CNY {best_category_sales:,})")


def full_analysis(df):
    """
    执行完整分析流程
    :param df: DataFrame
    :return: 分析结果字典
    """
    results = {}
    
    results['basic_stats'] = basic_statistics(df)
    results['category_stats'] = category_analysis(df)
    results['correlation'] = correlation_analysis(df)
    results['time_series'] = time_series_analysis(df)
    data_insights(df)
    
    return results