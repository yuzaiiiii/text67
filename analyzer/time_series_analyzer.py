# -*- coding: utf-8 -*-
"""
时间序列分析模块 (Time Series Analyzer Module)

职责：
- 分析数据随时间的变化趋势
- 计算增长率、环比等时间序列指标
- 识别时间序列中的关键节点（高峰、低谷）
- 为业务趋势预测提供基础

与其他模块的关系：
- 接收经过 transformer 处理的数据（包含日期类型）
- 分析结果供 visualization 模块绘制时间趋势图
- 时间序列指标供 insights 模块生成趋势洞察

设计原则：
- 专注于时间维度的分析
- 提供环比、累计等常用时间序列指标
- 支持灵活的时间粒度（日、周、月等）
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional

from config import (
    COL_DATE,
    COL_SALES,
    COL_QUANTITY,
    COL_PROFIT,
    COL_SALES_CHANGE,
)


def analyze_daily_trend(df: pd.DataFrame,
                         date_col: str = COL_DATE,
                         sort: bool = True) -> pd.DataFrame:
    """
    分析每日销售趋势
    
    功能说明：
    - 按日期排序后提取每日销售数据
    - 为时间趋势分析提供基础数据
    
    参数：
    :param df: 输入的数据框
    :param date_col: 日期列名
    :param sort: 是否按日期排序，默认 True
    :return: 以日期为索引的趋势数据框
    
    返回示例：
              销售额   销量    利润
    日期
    2025-01-01  12500   25  5000
    2025-01-02   8300   41  3320
    2025-01-03   5200  130  2600
    ...
    
    使用示例：
    >>> trend = analyze_daily_trend(df)
    >>> # 查看销售趋势
    >>> trend['销售额'].plot(kind='line')
    >>> # 计算日销售额均值
    >>> avg_daily_sales = trend['销售额'].mean()
    """
    if date_col not in df.columns:
        print(f"警告: 日期列 '{date_col}' 不存在")
        return pd.DataFrame()
    
    df_result = df.copy()
    
    # 按日期排序
    if sort:
        df_result = df_result.sort_values(by=date_col)
    
    # 提取关键列并设置日期为索引
    key_columns = [date_col, COL_SALES, COL_QUANTITY, COL_PROFIT]
    available_columns = [col for col in key_columns if col in df_result.columns]
    
    if len(available_columns) < 2:
        print("警告: 缺少必要的时间序列数据列")
        return pd.DataFrame()
    
    daily_trend = df_result[available_columns].set_index(date_col)
    
    return daily_trend


def calculate_growth_rates(df: pd.DataFrame,
                            date_col: str = COL_DATE,
                            value_col: str = COL_SALES,
                            sort: bool = True) -> pd.DataFrame:
    """
    计算增长率（环比）
    
    功能说明：
    - 计算与前一期相比的环比增长率
    - 识别快速增长或下滑的时期
    
    参数：
    :param df: 输入的数据框
    :param date_col: 日期列名
    :param value_col: 需要计算增长率的数值列名
    :param sort: 是否按日期排序
    :return: 包含增长率的数据框
    
    计算公式：
    环比增长率 = (当前值 - 上期值) / 上期值 * 100%
    
    返回示例：
              日期    销售额   销售额环比
    0 2025-01-01  12500       NaN
    1 2025-01-02   8300  -33.60
    2 2025-01-03   5200  -37.35
    3 2025-01-04  15600  200.00
    ...
    
    增长率解读：
    - 正值：增长
    - 负值：下滑
    - NaN：第一期没有上期数据
    
    使用示例：
    >>> growth = calculate_growth_rates(df)
    >>> # 找出增长最快的日期
    >>> max_growth_row = growth.loc[growth['销售额环比'].idxmax()]
    >>> print(f"最快增长日: {max_growth_row['日期']}, 增长率: {max_growth_row['销售额环比']:.2f}%")
    """
    if date_col not in df.columns:
        print(f"警告: 日期列 '{date_col}' 不存在")
        return pd.DataFrame()
    
    if value_col not in df.columns:
        print(f"警告: 数值列 '{value_col}' 不存在")
        return pd.DataFrame()
    
    df_result = df.copy()
    
    # 按日期排序
    if sort:
        df_result = df_result.sort_values(by=date_col).reset_index(drop=True)
    
    # 计算环比增长率
    change_col_name = f"{value_col}环比"
    df_result[change_col_name] = df_result[value_col].pct_change() * 100
    
    # 计算累计值
    cumulative_col_name = f"{value_col}累计"
    df_result[cumulative_col_name] = df_result[value_col].cumsum()
    
    return df_result


def identify_key_points(df: pd.DataFrame,
                         date_col: str = COL_DATE,
                         value_col: str = COL_SALES) -> Dict[str, Any]:
    """
    识别时间序列中的关键节点（高峰、低谷）
    
    功能说明：
    - 找出时间序列中的最大值和最小值及其发生时间
    - 计算平均值用于对比
    - 提供趋势分析的关键锚点
    
    参数：
    :param df: 输入的数据框
    :param date_col: 日期列名
    :param value_col: 数值列名
    :return: 包含关键节点信息的字典
    
    返回示例：
    {
        'column': '销售额',
        'peak': {
            'value': 15600,
            'date': '2025-01-04',
            'index': 3
        },
        'valley': {
            'value': 5200,
            'date': '2025-01-03',
            'index': 2
        },
        'mean': 9800.0,
        'peak_vs_mean': 1.59  # 峰值是均值的1.59倍
    }
    
    业务应用：
    - 高峰分析：为什么这天销售特别好？（促销活动？季节性因素？）
    - 低谷分析：为什么这天销售低迷？（库存问题？竞争因素？）
    - 与均值对比：评估异常程度
    
    使用示例：
    >>> key_points = identify_key_points(df)
    >>> print(f"销售高峰: {key_points['peak']['date']}, 销售额: {key_points['peak']['value']}")
    >>> print(f"销售低谷: {key_points['valley']['date']}, 销售额: {key_points['valley']['value']}")
    """
    result = {
        'column': value_col,
        'peak': {},
        'valley': {},
        'mean': None,
        'peak_vs_mean': None,
        'valley_vs_mean': None
    }
    
    if date_col not in df.columns or value_col not in df.columns:
        print("警告: 缺少必要的列，无法识别关键节点")
        return result
    
    # 找出峰值和谷值
    max_idx = df[value_col].idxmax()
    min_idx = df[value_col].idxmin()
    
    # 获取值
    max_val = df.loc[max_idx, value_col]
    min_val = df.loc[min_idx, value_col]
    mean_val = df[value_col].mean()
    
    # 获取日期
    max_date = df.loc[max_idx, date_col]
    min_date = df.loc[min_idx, date_col]
    
    if pd.api.types.is_datetime64_any_dtype(df[date_col]):
        max_date_str = max_date.strftime('%Y-%m-%d')
        min_date_str = min_date.strftime('%Y-%m-%d')
    else:
        max_date_str = str(max_date)
        min_date_str = str(min_date)
    
    # 构建结果
    result['peak'] = {
        'value': float(max_val),
        'date': max_date_str,
        'index': int(max_idx) if isinstance(max_idx, (int, np.integer)) else max_idx
    }
    
    result['valley'] = {
        'value': float(min_val),
        'date': min_date_str,
        'index': int(min_idx) if isinstance(min_idx, (int, np.integer)) else min_idx
    }
    
    result['mean'] = float(mean_val)
    
    # 计算与均值的比率
    if mean_val != 0:
        result['peak_vs_mean'] = float(max_val / mean_val)
        result['valley_vs_mean'] = float(min_val / mean_val)
    
    return result


def calculate_moving_average(df: pd.DataFrame,
                              value_col: str = COL_SALES,
                              window: int = 3,
                              center: bool = False) -> pd.Series:
    """
    计算移动平均值
    
    功能说明：
    - 平滑时间序列，消除短期波动
    - 识别长期趋势
    - 常用于趋势分析和预测
    
    参数：
    :param df: 输入的数据框
    :param value_col: 数值列名
    :param window: 移动窗口大小，默认3期
    :param center: 是否居中移动平均，默认 False
    :return: 移动平均值的 Series
    
    移动平均说明：
    - 简单移动平均 (SMA)：各期数据等权重
    - 用于平滑随机波动，凸显趋势
    - 窗口越大，平滑效果越强，但滞后越明显
    
    使用示例：
    >>> ma_3 = calculate_moving_average(df, window=3)
    >>> ma_7 = calculate_moving_average(df, window=7)
    >>> # 对比原数据和移动平均
    >>> import matplotlib.pyplot as plt
    >>> df['销售额'].plot(label='原始')
    >>> ma_3.plot(label='3期移动平均')
    >>> plt.legend()
    """
    if value_col not in df.columns:
        print(f"警告: 数值列 '{value_col}' 不存在")
        return pd.Series(dtype='float64')
    
    # 计算移动平均
    moving_avg = df[value_col].rolling(window=window, center=center).mean()
    
    return moving_avg


def print_time_series_report(df: pd.DataFrame,
                              date_col: str = COL_DATE,
                              value_col: str = COL_SALES) -> pd.DataFrame:
    """
    打印时间序列分析报告
    
    功能说明：
    - 格式化输出时间序列分析结果
    - 包含每日趋势、增长率变化、关键节点
    
    参数：
    :param df: 输入的数据框
    :param date_col: 日期列名
    :param value_col: 数值列名
    :return: 包含增长率的数据框
    
    输出示例：
    ============================================================
    时间序列分析
    ============================================================
    
    1. 每日销售趋势:
              销售额   销量    利润
    日期
    2025-01-01  12500   25  5000
    2025-01-02   8300   41  3320
    ...
    
    2. 销售额日环比变化:
              日期    销售额   销售额环比
    0 2025-01-01  12500     NaN
    1 2025-01-02   8300  -33.60
    2 2025-01-03   5200  -37.35
    3 2025-01-04  15600  200.00
    ...
    
    关键节点分析:
      销售高峰: 2025-01-04, 销售额: 15600 (是均值的 1.59 倍)
      销售低谷: 2025-01-03, 销售额: 5200 (是均值的 0.53 倍)
    """
    print("\n" + "="*60)
    print("时间序列分析")
    print("="*60)
    
    # 1. 每日趋势
    print("\n1. 每日销售趋势:")
    daily_trend = analyze_daily_trend(df, date_col)
    
    if not daily_trend.empty:
        print(daily_trend)
    else:
        print("警告: 无法分析每日趋势")
    
    # 2. 增长率
    print("\n2. 销售额日环比变化:")
    growth_df = calculate_growth_rates(df, date_col, value_col)
    
    if not growth_df.empty:
        # 显示关键列
        display_cols = [date_col, value_col]
        change_col = f"{value_col}环比"
        if change_col in growth_df.columns:
            display_cols.append(change_col)
        
        # 格式化显示
        df_display = growth_df[display_cols].copy()
        if change_col in df_display.columns:
            df_display[change_col] = df_display[change_col].round(2)
        
        print(df_display)
    else:
        print("警告: 无法计算增长率")
    
    # 3. 关键节点
    print("\n3. 关键节点分析:")
    key_points = identify_key_points(df, date_col, value_col)
    
    if key_points['peak']:
        peak = key_points['peak']
        peak_str = f"   销售高峰: {peak['date']}, {value_col}: {peak['value']:,}"
        if key_points['peak_vs_mean']:
            peak_str += f" (是均值的 {key_points['peak_vs_mean']:.2f} 倍)"
        print(peak_str)
    
    if key_points['valley']:
        valley = key_points['valley']
        valley_str = f"   销售低谷: {valley['date']}, {value_col}: {valley['value']:,}"
        if key_points['valley_vs_mean']:
            valley_str += f" (是均值的 {key_points['valley_vs_mean']:.2f} 倍)"
        print(valley_str)
    
    # 4. 增长率洞察
    if not growth_df.empty and change_col in growth_df.columns:
        print("\n4. 增长率洞察:")
        
        # 最大增长
        valid_growth = growth_df[growth_df[change_col].notna()]
        if not valid_growth.empty:
            max_growth_idx = valid_growth[change_col].idxmax()
            max_growth = valid_growth.loc[max_growth_idx, change_col]
            max_growth_date = valid_growth.loc[max_growth_idx, date_col]
            
            if pd.api.types.is_datetime64_any_dtype(valid_growth[date_col]):
                max_growth_date_str = max_growth_date.strftime('%Y-%m-%d')
            else:
                max_growth_date_str = str(max_growth_date)
            
            print(f"   最大增长日: {max_growth_date_str}, 增长率: {max_growth:.2f}%")
            
            # 最大下滑
            min_growth_idx = valid_growth[change_col].idxmin()
            min_growth = valid_growth.loc[min_growth_idx, change_col]
            min_growth_date = valid_growth.loc[min_growth_idx, date_col]
            
            if pd.api.types.is_datetime64_any_dtype(valid_growth[date_col]):
                min_growth_date_str = min_growth_date.strftime('%Y-%m-%d')
            else:
                min_growth_date_str = str(min_growth_date)
            
            print(f"   最大下滑日: {min_growth_date_str}, 增长率: {min_growth:.2f}%")
    
    return growth_df


# ==================== 模块功能说明 ====================
"""
时间序列分析模块 (time_series_analyzer.py) 功能总览：

1. 趋势分析函数
   - analyze_daily_trend(): 分析每日销售趋势

2. 增长率计算函数
   - calculate_growth_rates(): 计算环比增长率
   - calculate_moving_average(): 计算移动平均值

3. 关键节点识别函数
   - identify_key_points(): 识别高峰、低谷等关键节点

4. 报告输出函数
   - print_time_series_report(): 格式化打印完整报告

时间序列分析指标详解：

环比增长率：
- 衡量与前一期相比的变化程度
- 公式：(本期 - 上期) / 上期 × 100%
- 用途：识别短期变化趋势

移动平均：
- 平滑随机波动，凸显长期趋势
- 窗口大小选择：
  - 小窗口：响应快，但保留较多噪声
  - 大窗口：平滑效果好，但滞后明显

关键节点分析：
- 峰值（Peak）：局部最大值
- 谷值（Valley）：局部最小值
- 业务价值：
  - 分析峰值原因（促销、活动、季节性）
  - 分析谷值原因（库存、竞争、外部因素）

时间序列分析的业务应用：

1. 销售趋势预测
   - 基于历史趋势预测未来销售
   - 结合季节性因素调整

2. 异常检测
   - 识别与历史模式不符的异常值
   - 分析异常原因（数据错误？真实变化？）

3. 营销活动评估
   - 比较活动前后的销售变化
   - 计算活动带来的增量

4. 库存管理
   - 基于销售趋势预测需求
   - 优化库存水平

使用建议：
- 数据量少时：关注环比变化和关键节点
- 数据量多时：使用移动平均平滑，分析长期趋势
- 结合业务知识：时间序列分析需要结合实际业务场景解读
"""
