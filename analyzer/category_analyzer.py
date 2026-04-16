# -*- coding: utf-8 -*-
"""
产品类别分析模块 (Category Analyzer Module)

职责：
- 按产品类别进行分组统计
- 计算各类别的汇总指标（销售额、销量、利润等）
- 提供类别排名功能
- 分析各类别的表现差异

与其他模块的关系：
- 接收经过 transformer 处理的数据
- 分析结果供 visualization 模块绘制图表
- 排名数据供 insights 模块生成业务结论

设计原则：
- 支持灵活的聚合方式（sum, mean, count 等）
- 提供结构化返回值，便于后续处理
- 同时支持打印报告和程序调用
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional

from config import (
    COL_CATEGORY,
    COL_SALES,
    COL_QUANTITY,
    COL_COST,
    COL_PROFIT,
    COL_PROFIT_MARGIN,
)


def analyze_by_category(df: pd.DataFrame,
                         category_col: str = COL_CATEGORY,
                         agg_config: Dict[str, List[str]] = None) -> pd.DataFrame:
    """
    按产品类别进行分组统计分析
    
    功能说明：
    - 对数据按产品类别进行分组
    - 对各数值列应用指定的聚合函数
    - 返回结构化的统计结果，便于后续分析和可视化
    
    参数：
    :param df: 输入的数据框
    :param category_col: 产品类别列名
    :param agg_config: 聚合配置字典，格式为 {'列名': ['聚合函数1', '聚合函数2']}
                        支持的聚合函数：'sum', 'mean', 'count', 'min', 'max', 'std', 'median'
                        如果为 None，则使用默认配置
    :return: 按类别分组统计的数据框，列名格式为 "原列名_聚合函数名"
    
    默认聚合配置：
    {
        '销售额': ['sum', 'mean', 'count'],  # 总销售额、平均销售额、记录数
        '销量': ['sum', 'mean'],               # 总销量、平均销量
        '成本': ['sum', 'mean'],               # 总成本、平均成本
        '利润': ['sum', 'mean'],               # 总利润、平均利润
        '利润率': ['mean']                      # 平均利润率
    }
    
    返回示例：
              销售额_sum  销售额_mean  销售额_count  销量_sum  销量_mean  ...  利润_mean  利润率_mean
    产品类别
    家居用品     7100    7100.0          1      22     22.0  ...  3550.00     50.00
    服装鞋帽    17700    8850.0          2      88     44.0  ...  3540.00     40.00
    电子产品    42300   14100.0          3      84     28.0  ...  5633.33     39.96
    食品饮料    11300    5650.0          2     282    141.0  ...  2825.00     50.00
    
    使用示例：
    >>> category_stats = analyze_by_category(df)
    >>> # 获取电子产品的总销售额
    >>> electronics_sales = category_stats.loc['电子产品', '销售额_sum']
    >>> # 获取各类别的平均利润率排名
    >>> margin_ranking = category_stats['利润率_mean'].sort_values(ascending=False)
    """
    # 默认聚合配置
    if agg_config is None:
        agg_config = {
            COL_SALES: ['sum', 'mean', 'count'],
            COL_QUANTITY: ['sum', 'mean'],
            COL_COST: ['sum', 'mean'],
            COL_PROFIT: ['sum', 'mean'],
            COL_PROFIT_MARGIN: ['mean']
        }
    
    if category_col not in df.columns:
        print(f"警告: 产品类别列 '{category_col}' 不存在")
        return pd.DataFrame()
    
    # 过滤出实际存在的列
    available_config = {}
    for col, aggs in agg_config.items():
        if col in df.columns:
            available_config[col] = aggs
    
    if not available_config:
        print("警告: 没有可用于聚合的列")
        return pd.DataFrame()
    
    # 执行分组聚合
    category_stats = df.groupby(category_col).agg(available_config).round(2)
    
    # 展平多层列索引
    category_stats.columns = ['_'.join(col) for col in category_stats.columns]
    
    return category_stats


def rank_categories_by_sales(df: pd.DataFrame,
                              category_col: str = COL_CATEGORY,
                              sales_col: str = COL_SALES,
                              ascending: bool = False) -> pd.Series:
    """
    按销售额对产品类别进行排名
    
    功能说明：
    - 计算每个类别的总销售额
    - 按销售额进行排序（默认降序）
    - 返回排名序列，便于分析和可视化
    
    参数：
    :param df: 输入的数据框
    :param category_col: 产品类别列名
    :param sales_col: 销售额列名
    :param ascending: 是否升序排列，默认 False（降序，从高到低）
    :return: 按销售额排名的 Series，索引为产品类别，值为总销售额
    
    返回示例：
    产品类别
    电子产品    42300
    服装鞋帽    17700
    食品饮料    11300
    家居用品     7100
    Name: 销售额, dtype: int64
    
    使用示例：
    >>> sales_ranking = rank_categories_by_sales(df)
    >>> print(f"销售额最高的类别: {sales_ranking.index[0]}")
    >>> print(f"销售额: {sales_ranking.iloc[0]:,}")
    >>> # 可视化时可以直接使用
    >>> import matplotlib.pyplot as plt
    >>> sales_ranking.plot(kind='bar')
    """
    if category_col not in df.columns or sales_col not in df.columns:
        print(f"警告: 缺少必要的列，无法进行销售额排名")
        return pd.Series(dtype='float64')
    
    # 按类别分组计算总销售额
    sales_by_category = df.groupby(category_col)[sales_col].sum()
    
    # 按销售额排序
    sales_ranking = sales_by_category.sort_values(ascending=ascending)
    
    return sales_ranking


def rank_categories_by_margin(df: pd.DataFrame,
                               category_col: str = COL_CATEGORY,
                               margin_col: str = COL_PROFIT_MARGIN,
                               ascending: bool = False) -> pd.Series:
    """
    按平均利润率对产品类别进行排名
    
    功能说明：
    - 计算每个类别的平均利润率
    - 按利润率进行排序
    - 利润率是盈利能力的重要指标
    
    参数：
    :param df: 输入的数据框
    :param category_col: 产品类别列名
    :param margin_col: 利润率列名
    :param ascending: 是否升序排列，默认 False（降序，从高到低）
    :return: 按平均利润率排名的 Series
    
    返回示例：
    产品类别
    家居用品    50.000000
    食品饮料    50.000000
    服装鞋帽    40.000000
    电子产品    39.961478
    Name: 利润率, dtype: float64
    
    业务解读：
    - 高利润率的产品类别可能是重点关注对象
    - 可以结合销售额排名分析，找出"高销量高利润"的黄金品类
    - 低利润率的产品可能需要优化成本或定价策略
    
    使用示例：
    >>> margin_ranking = rank_categories_by_margin(df)
    >>> print(f"利润率最高的类别: {margin_ranking.index[0]}")
    >>> print(f"平均利润率: {margin_ranking.iloc[0]:.2f}%")
    """
    if category_col not in df.columns or margin_col not in df.columns:
        print(f"警告: 缺少必要的列，无法进行利润率排名")
        return pd.Series(dtype='float64')
    
    # 按类别分组计算平均利润率
    margin_by_category = df.groupby(category_col)[margin_col].mean()
    
    # 按利润率排序
    margin_ranking = margin_by_category.sort_values(ascending=ascending)
    
    return margin_ranking


def get_category_performance_comparison(df: pd.DataFrame,
                                         category_col: str = COL_CATEGORY) -> pd.DataFrame:
    """
    获取各类别综合表现对比
    
    功能说明：
    - 整合销售额、销量、利润、利润率等多个指标
    - 便于进行多维度的类别比较
    - 为业务决策提供综合视图
    
    参数：
    :param df: 输入的数据框
    :param category_col: 产品类别列名
    :return: 包含各类别关键指标的对比数据框
    
    计算的指标：
    - 总销售额 (total_sales)
    - 总销量 (total_quantity)
    - 总利润 (total_profit)
    - 平均利润率 (avg_margin)
    - 记录数 (record_count)
    - 销售额占比 (sales_share)
    
    使用示例：
    >>> comparison = get_category_performance_comparison(df)
    >>> # 找出销售额占比超过30%的类别
    >>> high_share = comparison[comparison['sales_share'] > 30]
    >>> print(f"核心品类:\n{high_share}")
    """
    if category_col not in df.columns:
        return pd.DataFrame()
    
    # 按类别分组
    grouped = df.groupby(category_col)
    
    # 计算各指标
    comparison = pd.DataFrame({
        'total_sales': grouped[COL_SALES].sum(),
        'total_quantity': grouped[COL_QUANTITY].sum(),
        'total_profit': grouped[COL_PROFIT].sum(),
        'avg_margin': grouped[COL_PROFIT_MARGIN].mean().round(2),
        'record_count': grouped.size()
    })
    
    # 计算销售额占比
    total_sales = comparison['total_sales'].sum()
    comparison['sales_share'] = (comparison['total_sales'] / total_sales * 100).round(2)
    
    return comparison


def print_category_analysis_report(df: pd.DataFrame,
                                    category_col: str = COL_CATEGORY) -> pd.DataFrame:
    """
    打印产品类别分析报告
    
    功能说明：
    - 格式化输出产品类别分析结果
    - 包含汇总统计、销售额排名、利润率排名
    - 提供人类可读的完整报告
    
    参数：
    :param df: 输入的数据框
    :param category_col: 产品类别列名
    :return: 按类别分组统计的数据框
    
    输出示例：
    ============================================================
    产品类别分析
    ============================================================
    
    1. 各产品类别汇总统计:
              销售额_sum  销售额_mean  销售额_count  销量_sum  ...  利润率_mean
    产品类别
    家居用品     7100    7100.0          1      22  ...     50.00
    服装鞋帽    17700    8850.0          2      88  ...     40.00
    电子产品    42300   14100.0          3      84  ...     39.96
    食品饮料    11300    5650.0          2     282  ...     50.00
    
    2. 销售额排名:
    产品类别
    电子产品    42300
    服装鞋帽    17700
    食品饮料    11300
    家居用品     7100
    Name: 销售额, dtype: int64
    
    3. 平均利润率排名:
    产品类别
    家居用品    50.000000
    食品饮料    50.000000
    服装鞋帽    40.000000
    电子产品    39.961478
    Name: 利润率, dtype: float64
    """
    print("\n" + "="*60)
    print("产品类别分析")
    print("="*60)
    
    # 1. 汇总统计
    category_stats = analyze_by_category(df, category_col)
    
    if not category_stats.empty:
        print("\n1. 各产品类别汇总统计:")
        print(category_stats)
    else:
        print("\n警告: 无法进行类别汇总统计")
    
    # 2. 销售额排名
    print("\n2. 销售额排名:")
    sales_ranking = rank_categories_by_sales(df, category_col)
    print(sales_ranking)
    
    # 3. 利润率排名
    print("\n3. 平均利润率排名:")
    margin_ranking = rank_categories_by_margin(df, category_col)
    print(margin_ranking)
    
    # 4. 综合对比（如果有足够数据）
    if not category_stats.empty and len(category_stats) > 0:
        print("\n4. 关键洞察:")
        
        if not sales_ranking.empty:
            top_category = sales_ranking.index[0]
            top_sales = sales_ranking.iloc[0]
            print(f"   - 销售额最高的类别: {top_category} (CNY {top_sales:,})")
            
            if len(sales_ranking) > 1:
                bottom_category = sales_ranking.index[-1]
                bottom_sales = sales_ranking.iloc[-1]
                print(f"   - 销售额最低的类别: {bottom_category} (CNY {bottom_sales:,})")
        
        if not margin_ranking.empty:
            top_margin_category = margin_ranking.index[0]
            top_margin = margin_ranking.iloc[0]
            print(f"   - 利润率最高的类别: {top_margin_category} ({top_margin:.2f}%)")
    
    return category_stats


# ==================== 模块功能说明 ====================
"""
产品类别分析模块 (category_analyzer.py) 功能总览：

1. 分组统计函数
   - analyze_by_category(): 灵活的分组聚合统计，支持多种聚合函数
   - get_category_performance_comparison(): 综合表现对比视图

2. 排名函数
   - rank_categories_by_sales(): 按销售额排名
   - rank_categories_by_margin(): 按利润率排名

3. 报告输出函数
   - print_category_analysis_report(): 格式化打印完整的类别分析报告

业务价值：

销售额分析：
- 识别核心贡献品类，聚焦资源投入
- 发现低迷品类，分析原因（市场因素？运营因素？）
- 评估品类组合的健康度

利润率分析：
- 高利润率品类可能是"现金牛"，需要保持
- 低利润率品类需要审视：成本过高？定价过低？
- 结合销量分析：薄利多销 vs 厚利少销

综合分析：
- 理想状态：高销售额 + 高利润率
- 需要优化：高销售额 + 低利润率（成本优化）
- 需要关注：低销售额 + 高利润率（市场推广）
- 需要调整：低销售额 + 低利润率（重新定位或淘汰）

使用建议：
- 定期分析品类表现，及时调整策略
- 结合时间维度分析品类的趋势变化
- 与竞品数据对比，评估市场地位
"""
