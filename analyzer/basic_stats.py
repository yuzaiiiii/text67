# -*- coding: utf-8 -*-
"""
基本统计分析模块 (Basic Statistics Module)

职责：
- 计算数值字段的描述性统计量
- 分析各字段的最值及其所在位置
- 提供基础的统计信息汇总

与其他模块的关系：
- 接收经过 transformer 处理的数据
- 统计结果可以被 insights 模块使用
- 统计数据可以被 report_generator 模块导出

设计原则：
- 统计计算与打印输出分离
- 提供结构化的数据返回，便于程序使用
- 同时提供人类可读的打印输出
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional

from config import (
    NUMERIC_COLUMNS,
    COL_DATE,
    COL_CATEGORY,
    COL_SALES,
    COL_QUANTITY,
    COL_COST,
    COL_PROFIT,
    COL_PROFIT_MARGIN,
    COL_UNIT_PRICE,
)


def calculate_basic_statistics(df: pd.DataFrame, 
                                numeric_columns: List[str] = None) -> pd.DataFrame:
    """
    计算基本描述性统计量
    
    功能说明：
    - 计算数值列的统计摘要
    - 包含计数、均值、标准差、最小值、25%分位数、中位数、75%分位数、最大值
    
    参数：
    :param df: 输入的数据框
    :param numeric_columns: 需要统计的数值列名列表，如果为 None 则使用默认列表
    :return: 描述性统计结果的数据框，行索引为统计量，列索引为字段名
    
    返回示例：
              销售额      销量       成本       利润    利润率      单价
    count      8.00    8.00     8.00     8.00   8.00    8.00
    mean    9800.00   59.50  5652.50  4147.50  43.74  289.46
    std     3870.03   51.31  2578.18  1316.97   5.19  199.46
    min     5200.00   22.00  2600.00  2600.00  39.74   40.00
    25%     6850.00   27.25  3425.00  3252.50  40.00  160.03
    50%     8850.00   36.00  5310.00  3655.00  40.07  262.58
    75%    12925.00   67.75  7750.00  5175.00  50.00  500.81
    max    15600.00  152.00  9400.00  6200.00  50.00  507.14
    
    统计量说明：
    - count: 非空值的数量
    - mean: 算术平均值
    - std: 标准差（衡量数据离散程度）
    - min: 最小值
    - 25%: 第一四分位数（25%的数据小于等于此值）
    - 50%: 中位数（第二四分位数）
    - 75%: 第三四分位数
    - max: 最大值
    
    使用示例：
    >>> stats = calculate_basic_statistics(df)
    >>> print(f"平均销售额: {stats.loc['mean', '销售额']:.2f}")
    >>> print(f"最大利润: {stats.loc['max', '利润']:.2f}")
    """
    if numeric_columns is None:
        numeric_columns = NUMERIC_COLUMNS
    
    # 过滤出实际存在的列
    available_columns = [col for col in numeric_columns if col in df.columns]
    
    if not available_columns:
        print("警告: 没有找到可用于统计的数值列")
        return pd.DataFrame()
    
    # 计算描述性统计
    desc_stats = df[available_columns].describe()
    
    return desc_stats


def analyze_extreme_values(df: pd.DataFrame, 
                            column: str,
                            date_col: str = COL_DATE,
                            category_col: str = COL_CATEGORY) -> Dict[str, Any]:
    """
    分析指定字段的最值及其上下文信息
    
    功能说明：
    - 找出指定字段的最大值和最小值
    - 同时返回最值发生的日期和产品类别
    - 提供完整的上下文信息，便于业务分析
    
    参数：
    :param df: 输入的数据框
    :param column: 需要分析的字段名
    :param date_col: 日期列名，用于获取最值发生的日期
    :param category_col: 产品类别列名，用于获取最值发生的产品类别
    :return: 包含最值信息的字典，结构如下：
        {
            'column': 字段名,
            'max': {
                'value': 最大值,
                'index': 所在行索引,
                'date': 发生日期 (字符串),
                'category': 产品类别
            },
            'min': {
                'value': 最小值,
                'index': 所在行索引,
                'date': 发生日期 (字符串),
                'category': 产品类别
            }
        }
    
    使用示例：
    >>> result = analyze_extreme_values(df, '销售额')
    >>> print(f"最高销售额: {result['max']['value']}")
    >>> print(f"发生日期: {result['max']['date']}")
    >>> print(f"产品类别: {result['max']['category']}")
    
    边界处理：
    - 如果指定的列不存在，返回空字典
    - 如果日期列不存在，日期字段为 None
    - 如果产品类别列不存在，类别字段为 None
    """
    result = {
        'column': column,
        'max': {},
        'min': {}
    }
    
    if column not in df.columns:
        print(f"警告: 列 '{column}' 不存在，无法分析最值")
        return result
    
    # 找到最大值和最小值的位置
    max_idx = df[column].idxmax()
    min_idx = df[column].idxmin()
    
    # 获取最值
    max_val = df.loc[max_idx, column]
    min_val = df.loc[min_idx, column]
    
    # 获取日期信息
    max_date = None
    min_date = None
    if date_col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[date_col]):
            max_date = df.loc[max_idx, date_col].strftime('%Y-%m-%d')
            min_date = df.loc[min_idx, date_col].strftime('%Y-%m-%d')
        else:
            max_date = str(df.loc[max_idx, date_col])
            min_date = str(df.loc[min_idx, date_col])
    
    # 获取产品类别信息
    max_category = None
    min_category = None
    if category_col in df.columns:
        max_category = df.loc[max_idx, category_col]
        min_category = df.loc[min_idx, category_col]
    
    # 构建结果
    result['max'] = {
        'value': float(max_val),
        'index': int(max_idx) if isinstance(max_idx, (int, np.integer)) else max_idx,
        'date': max_date,
        'category': max_category
    }
    
    result['min'] = {
        'value': float(min_val),
        'index': int(min_idx) if isinstance(min_idx, (int, np.integer)) else min_idx,
        'date': min_date,
        'category': min_category
    }
    
    return result


def analyze_all_extreme_values(df: pd.DataFrame,
                                numeric_columns: List[str] = None) -> Dict[str, Dict[str, Any]]:
    """
    分析所有数值字段的最值
    
    功能说明：
    - 对所有指定的数值字段逐一进行最值分析
    - 返回一个字典，键为字段名，值为该字段的最值分析结果
    
    参数：
    :param df: 输入的数据框
    :param numeric_columns: 需要分析的数值列名列表
    :return: 包含所有字段最值信息的字典
    
    使用示例：
    >>> all_extremes = analyze_all_extreme_values(df)
    >>> for column, result in all_extremes.items():
    ...     print(f"\n{column}:")
    ...     print(f"  最大值: {result['max']['value']} (日期: {result['max']['date']})")
    ...     print(f"  最小值: {result['min']['value']} (日期: {result['min']['date']})")
    """
    if numeric_columns is None:
        numeric_columns = NUMERIC_COLUMNS
    
    results = {}
    
    for column in numeric_columns:
        if column in df.columns:
            results[column] = analyze_extreme_values(df, column)
    
    return results


def print_basic_stats_report(df: pd.DataFrame,
                              numeric_columns: List[str] = None) -> pd.DataFrame:
    """
    打印基本统计报告
    
    功能说明：
    - 格式化输出基本统计信息
    - 同时输出描述性统计和最值分析
    - 提供人类可读的报告格式
    
    参数：
    :param df: 输入的数据框
    :param numeric_columns: 需要统计的数值列名列表
    :return: 描述性统计结果的数据框
    
    输出示例：
    ============================================================
    核心统计结果
    ============================================================
    
    1. 数值字段描述性统计:
              销售额      销量       成本       利润    利润率      单价
    count      8.00    8.00     8.00     8.00   8.00    8.00
    mean    9800.00   59.50  5652.50  4147.50  43.74  289.46
    ...
    
    2. 各字段最值:
    
    销售额:
      最大值: 15600.00 (日期: 2025-01-04, 产品类别: 电子产品)
      最小值: 5200.00 (日期: 2025-01-03, 产品类别: 食品饮料)
    
    销量:
      最大值: 152.00 (日期: 2025-01-07, 产品类别: 食品饮料)
      最小值: 22.00 (日期: 2025-01-05, 产品类别: 家居用品)
    ...
    """
    print("\n" + "="*60)
    print("核心统计结果")
    print("="*60)
    
    # 1. 描述性统计
    desc_stats = calculate_basic_statistics(df, numeric_columns)
    
    if not desc_stats.empty:
        print("\n1. 数值字段描述性统计:")
        print(desc_stats.round(2))
    else:
        print("\n警告: 无法计算描述性统计")
    
    # 2. 最值分析
    print("\n2. 各字段最值:")
    
    all_extremes = analyze_all_extreme_values(df, numeric_columns)
    
    for column, result in all_extremes.items():
        if not result.get('max'):
            continue
            
        max_info = result['max']
        min_info = result['min']
        
        print(f"\n{column}:")
        
        max_str = f"  最大值: {max_info['value']:.2f}"
        if max_info['date']:
            max_str += f" (日期: {max_info['date']}"
            if max_info['category']:
                max_str += f", 产品类别: {max_info['category']}"
            max_str += ")"
        print(max_str)
        
        min_str = f"  最小值: {min_info['value']:.2f}"
        if min_info['date']:
            min_str += f" (日期: {min_info['date']}"
            if min_info['category']:
                min_str += f", 产品类别: {min_info['category']}"
            min_str += ")"
        print(min_str)
    
    return desc_stats


# ==================== 模块功能说明 ====================
"""
基本统计分析模块 (basic_stats.py) 功能总览：

1. 描述性统计函数
   - calculate_basic_statistics(): 计算数值列的统计摘要（均值、标准差、分位数等）
   
2. 最值分析函数
   - analyze_extreme_values(): 分析单个字段的最值及其上下文
   - analyze_all_extreme_values(): 批量分析所有数值字段的最值
   
3. 报告输出函数
   - print_basic_stats_report(): 格式化打印完整的统计报告

统计指标详解：

描述性统计：
- count: 数据点数量，用于判断数据完整性
- mean: 平均值，反映数据的中心趋势
- std: 标准差，衡量数据的离散程度（越大越分散）
- min/max: 极值，用于识别异常值
- 25%/50%/75%: 四分位数，用于理解数据分布

最值分析的业务价值：
- 最高销售额日：了解最佳销售表现的时间和产品
- 最低销售额日：分析销售低迷的原因
- 最高利润率：识别高盈利产品
- 最低单价：了解低价产品策略

使用建议：
- 探索性数据分析：先看描述性统计了解数据概览
- 异常检测：关注最值与均值的差异
- 趋势分析：结合时间序列看最值的分布
"""
