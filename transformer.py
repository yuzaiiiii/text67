# -*- coding: utf-8 -*-
"""
数据转换模块 (Data Transformer Module)

职责：
- 数据类型转换（日期格式、数值类型等）
- 衍生特征计算（利润、利润率、单价等）
- 时间序列特征生成（环比、同比等）
- 数据标准化和归一化
- 提供数据转换的工具函数

与其他模块的关系：
- 从 data_loader.py 获取原始数据
- 转换后的数据供 analyzer 模块和 visualization 模块使用

设计原则：
- 纯函数：函数不修改输入数据，返回新的转换后的数据
- 可组合：可以链式调用多个转换函数
- 单一职责：每个函数只负责一种类型的转换
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional

from config import (
    COL_DATE,
    COL_CATEGORY,
    COL_SALES,
    COL_QUANTITY,
    COL_COST,
    COL_PROFIT,
    COL_PROFIT_MARGIN,
    COL_UNIT_PRICE,
    COL_SALES_CHANGE,
)


def convert_date_types(df: pd.DataFrame, date_col: str = COL_DATE) -> pd.DataFrame:
    """
    转换日期列的数据类型
    
    功能说明：
    - 将字符串格式的日期转换为 pandas datetime 类型
    - 支持多种日期格式的自动识别
    - 处理无效日期值
    
    参数：
    :param df: 输入的数据框
    :param date_col: 日期列名，默认使用配置中的 COL_DATE
    :return: 转换后的数据框
    
    使用示例：
    >>> df = pd.DataFrame({'日期': ['2025-01-01', '2025-01-02'], '销售额': [100, 200]})
    >>> converted = convert_date_types(df)
    >>> print(converted['日期'].dtype)
    datetime64[ns]
    
    注意事项：
    - 此函数不会修改原始数据框，返回副本
    - 如果日期列不存在，函数会打印警告并返回原始数据
    """
    if date_col not in df.columns:
        print(f"警告: 日期列 '{date_col}' 不存在，跳过类型转换")
        return df.copy()
    
    df_result = df.copy()
    
    # 转换日期类型
    df_result[date_col] = pd.to_datetime(
        df_result[date_col],
        errors='coerce'  # 无效值转换为 NaT
    )
    
    # 检查转换结果
    invalid_count = df_result[date_col].isna().sum()
    if invalid_count > 0:
        print(f"警告: 发现 {invalid_count} 个无效日期值，已转换为 NaT")
    
    return df_result


def calculate_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    计算衍生特征
    
    功能说明：
    - 基于现有字段计算新的业务指标
    - 这些特征是数据分析的基础
    
    计算的字段：
    1. 利润 (COL_PROFIT) = 销售额 - 成本
    2. 利润率 (COL_PROFIT_MARGIN) = 利润 / 销售额 * 100%
    3. 单价 (COL_UNIT_PRICE) = 销售额 / 销量
    
    参数：
    :param df: 输入的数据框，必须包含销售额、销量、成本列
    :return: 添加了衍生特征的数据框
    
    使用示例：
    >>> df = pd.DataFrame({
    ...     '销售额': [1000, 2000],
    ...     '销量': [10, 20],
    ...     '成本': [600, 1200]
    ... })
    >>> enhanced = calculate_derived_features(df)
    >>> print(enhanced[['利润', '利润率', '单价']])
       利润   利润率     单价
    0  400  40.0  100.0
    1  800  40.0  100.0
    
    边界处理：
    - 当销量为0时，单价会是 inf（无穷大）
    - 当销售额为0时，利润率会是 inf 或 -inf
    - 建议在计算前先进行数据清洗
    """
    df_result = df.copy()
    
    # 检查必要的列是否存在
    required_cols = [COL_SALES, COL_QUANTITY, COL_COST]
    missing_cols = [col for col in required_cols if col not in df_result.columns]
    
    if missing_cols:
        print(f"警告: 缺少必要的列 {missing_cols}，无法计算衍生特征")
        return df_result
    
    # 计算利润
    df_result[COL_PROFIT] = df_result[COL_SALES] - df_result[COL_COST]
    
    # 计算利润率（处理除零情况）
    df_result[COL_PROFIT_MARGIN] = np.where(
        df_result[COL_SALES] != 0,
        (df_result[COL_PROFIT] / df_result[COL_SALES]) * 100,
        0  # 销售额为0时利润率为0
    )
    
    # 计算单价（处理除零情况）
    df_result[COL_UNIT_PRICE] = np.where(
        df_result[COL_QUANTITY] != 0,
        df_result[COL_SALES] / df_result[COL_QUANTITY],
        0  # 销量为0时单价为0
    )
    
    return df_result


def calculate_time_series_features(df: pd.DataFrame, 
                                    date_col: str = COL_DATE,
                                    value_col: str = COL_SALES,
                                    sort: bool = True) -> pd.DataFrame:
    """
    计算时间序列特征
    
    功能说明：
    - 计算日环比变化率
    - 计算累计值
    - 计算移动平均（可选）
    
    参数：
    :param df: 输入的数据框
    :param date_col: 日期列名
    :param value_col: 需要计算变化率的数值列名
    :param sort: 是否按日期排序，默认 True
    :return: 添加了时间序列特征的数据框
    
    使用示例：
    >>> df = pd.DataFrame({
    ...     '日期': pd.to_datetime(['2025-01-01', '2025-01-02', '2025-01-03']),
    ...     '销售额': [100, 150, 120]
    ... })
    >>> result = calculate_time_series_features(df)
    >>> print(result[['销售额', '销售额环比']])
       销售额     销售额环比
    0    100       NaN
    1    150  50.000000
    2    120 -20.000000
    
    公式说明：
    - 环比变化率 = (当前值 - 上期值) / 上期值 * 100%
    - 第一天的环比值为 NaN（没有上期数据）
    """
    df_result = df.copy()
    
    if date_col not in df_result.columns:
        print(f"警告: 日期列 '{date_col}' 不存在，跳过时间序列计算")
        return df_result
    
    if value_col not in df_result.columns:
        print(f"警告: 数值列 '{value_col}' 不存在，跳过时间序列计算")
        return df_result
    
    # 按日期排序
    if sort:
        df_result = df_result.sort_values(by=date_col).reset_index(drop=True)
    
    # 计算环比变化率
    change_col_name = f"{value_col}环比"
    df_result[change_col_name] = df_result[value_col].pct_change() * 100
    
    # 计算累计值
    cumulative_col_name = f"{value_col}累计"
    df_result[cumulative_col_name] = df_result[value_col].cumsum()
    
    return df_result


def normalize_column(df: pd.DataFrame, 
                      column: str,
                      method: str = 'minmax') -> pd.DataFrame:
    """
    对指定列进行标准化处理
    
    功能说明：
    - 支持多种标准化方法
    - 用于消除量纲影响，便于比较不同量级的数据
    
    参数：
    :param df: 输入的数据框
    :param column: 需要标准化的列名
    :param method: 标准化方法，可选值：
        - 'minmax': 最小-最大归一化，将数据映射到 [0, 1]
        - 'zscore': Z-score 标准化，均值为0，标准差为1
        - 'log': 对数变换，用于右偏数据
    :return: 添加了标准化列的数据框
    
    使用示例：
    >>> df = pd.DataFrame({'销售额': [100, 200, 300, 400, 500]})
    >>> result = normalize_column(df, '销售额', method='minmax')
    >>> print(result)
       销售额  销售额_minmax
    0    100         0.00
    1    200         0.25
    2    300         0.50
    3    400         0.75
    4    500         1.00
    
    方法说明：
    1. Min-Max 归一化: (x - min) / (max - min)
       - 适用于数据在固定范围内的情况
       - 缺点：对异常值敏感
    
    2. Z-score 标准化: (x - mean) / std
       - 适用于数据近似正态分布的情况
       - 结果无边界
    
    3. 对数变换: log(x + 1)
       - 适用于右偏分布的数据
       - 可以压缩数据量级
    """
    df_result = df.copy()
    
    if column not in df_result.columns:
        print(f"警告: 列 '{column}' 不存在，跳过标准化")
        return df_result
    
    new_col_name = f"{column}_{method}"
    
    if method == 'minmax':
        min_val = df_result[column].min()
        max_val = df_result[column].max()
        if max_val != min_val:
            df_result[new_col_name] = (df_result[column] - min_val) / (max_val - min_val)
        else:
            df_result[new_col_name] = 0.5  # 所有值相同的情况
            
    elif method == 'zscore':
        mean_val = df_result[column].mean()
        std_val = df_result[column].std()
        if std_val != 0:
            df_result[new_col_name] = (df_result[column] - mean_val) / std_val
        else:
            df_result[new_col_name] = 0  # 标准差为0的情况
            
    elif method == 'log':
        # 加1避免log(0)
        df_result[new_col_name] = np.log1p(df_result[column])
        
    else:
        print(f"警告: 未知的标准化方法 '{method}'，支持的方法: minmax, zscore, log")
        return df_result
    
    return df_result


def apply_full_transformation_pipeline(df: pd.DataFrame) -> pd.DataFrame:
    """
    应用完整的数据转换流水线
    
    功能说明：
    - 串联执行所有必要的数据转换步骤
    - 提供一站式的数据预处理方案
    
    转换步骤：
    1. 日期类型转换
    2. 衍生特征计算
    3. 时间序列特征计算
    
    参数：
    :param df: 原始数据框
    :return: 完成所有转换的数据框
    
    使用示例：
    >>> raw_df = load_data('data.csv')
    >>> processed_df = apply_full_transformation_pipeline(raw_df)
    >>> # 现在 processed_df 包含了所有衍生特征
    
    扩展建议：
    - 可以根据业务需求添加更多转换步骤
    - 可以添加参数控制启用哪些转换
    - 可以添加转换日志记录
    """
    # 步骤1: 日期类型转换
    df = convert_date_types(df)
    
    # 步骤2: 衍生特征计算
    df = calculate_derived_features(df)
    
    # 步骤3: 时间序列特征计算
    df = calculate_time_series_features(df)
    
    return df


# ==================== 模块功能说明 ====================
"""
数据转换模块 (transformer.py) 功能总览：

1. 类型转换函数
   - convert_date_types(): 日期格式转换
   
2. 特征工程函数
   - calculate_derived_features(): 计算衍生业务指标
   - calculate_time_series_features(): 计算时间序列特征
   
3. 数据标准化函数
   - normalize_column(): 多种标准化方法支持
   
4. 流水线函数
   - apply_full_transformation_pipeline(): 一站式预处理

设计理念：
- 每个函数都是独立的，可以单独使用，也可以组合使用
- 纯函数设计：不修改输入数据，返回新的数据副本
- 防御性编程：包含完善的参数检查和边界处理
- 可扩展性：易于添加新的转换方法

使用建议：
- 简单场景：直接使用 apply_full_transformation_pipeline()
- 复杂场景：根据需要组合各个独立的转换函数
- 特殊需求：使用 normalize_column() 进行自定义标准化
"""
