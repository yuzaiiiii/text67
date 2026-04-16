# -*- coding: utf-8 -*-
"""
相关性分析模块 (Correlation Analyzer Module)

职责：
- 计算数值变量之间的相关性
- 识别高度相关的变量对
- 分析变量之间的线性关系
- 为业务决策提供数据驱动的洞察

与其他模块的关系：
- 接收经过 transformer 处理的数据
- 分析结果供 insights 模块解释业务含义
- 相关性矩阵可用于可视化（热力图）

设计原则：
- 使用 Pearson 相关系数作为主要方法
- 提供阈值化识别强相关关系
- 结合业务知识解释统计结果
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional

from config import (
    NUMERIC_COLUMNS,
    HIGH_CORRELATION_THRESHOLD,
    MEDIUM_CORRELATION_THRESHOLD,
)


def calculate_correlation_matrix(df: pd.DataFrame,
                                  numeric_columns: List[str] = None,
                                  method: str = 'pearson') -> pd.DataFrame:
    """
    计算相关性矩阵
    
    功能说明：
    - 计算数值列之间的相关系数矩阵
    - 支持多种相关性计算方法
    - 返回对称矩阵，对角线值为 1（变量与自身完全相关）
    
    参数：
    :param df: 输入的数据框
    :param numeric_columns: 需要计算相关性的数值列名列表
    :param method: 相关性计算方法，可选值：
        - 'pearson': Pearson 相关系数（默认，适用于线性关系）
        - 'kendall': Kendall 秩相关系数
        - 'spearman': Spearman 秩相关系数
    :return: 相关性矩阵数据框
    
    返回示例：
               销售额      销量      成本      利润    利润率      单价
    销售额   1.000  -0.669   0.997   0.987  -0.789   0.909
    销量   -0.669   1.000  -0.675  -0.645   0.675  -0.829
    成本     0.997  -0.675   1.000   0.971  -0.834   0.892
    利润     0.987  -0.645   0.971   1.000  -0.684   0.926
    利润率  -0.789   0.675  -0.834  -0.684   1.000  -0.646
    单价     0.909  -0.829   0.892   0.926  -0.646   1.000
    
    相关系数解读：
    - 1.0: 完全正相关
    - 0.7 ~ 0.99: 强正相关
    - 0.5 ~ 0.69: 中等正相关
    - 0.3 ~ 0.49: 弱正相关
    - -0.29 ~ 0.29: 几乎不相关
    - -0.49 ~ -0.3: 弱负相关
    - -0.69 ~ -0.5: 中等负相关
    - -0.99 ~ -0.7: 强负相关
    - -1.0: 完全负相关
    
    使用示例：
    >>> corr_matrix = calculate_correlation_matrix(df)
    >>> # 获取销售额与利润的相关性
    >>> sales_profit_corr = corr_matrix.loc['销售额', '利润']
    >>> print(f"销售额与利润的相关性: {sales_profit_corr:.3f}")
    """
    if numeric_columns is None:
        numeric_columns = NUMERIC_COLUMNS
    
    # 过滤出实际存在的列
    available_columns = [col for col in numeric_columns if col in df.columns]
    
    if len(available_columns) < 2:
        print("警告: 需要至少2个数值列才能计算相关性")
        return pd.DataFrame()
    
    # 计算相关性矩阵
    corr_matrix = df[available_columns].corr(method=method)
    
    return corr_matrix


def find_highly_correlated_pairs(corr_matrix: pd.DataFrame,
                                     threshold: float = None) -> List[Dict[str, Any]]:
    """
    找出高度相关的变量对
    
    功能说明：
    - 从相关性矩阵中筛选出强相关的变量对
    - 每对只返回一次（避免重复）
    - 提供结构化的返回结果
    
    参数：
    :param corr_matrix: 相关性矩阵
    :param threshold: 相关性阈值，绝对值超过此阈值的视为高度相关
                        如果为 None，使用配置中的 HIGH_CORRELATION_THRESHOLD
    :return: 高度相关变量对列表，每个元素为字典：
        [
            {
                'variable1': '销售额',
                'variable2': '利润',
                'correlation': 0.987,
                'strength': '强正相关'
            },
            ...
        ]
    
    使用示例：
    >>> corr_matrix = calculate_correlation_matrix(df)
    >>> high_corr_pairs = find_highly_correlated_pairs(corr_matrix)
    >>> for pair in high_corr_pairs:
    ...     print(f"{pair['variable1']} 与 {pair['variable2']}: {pair['correlation']:.3f}")
    """
    if threshold is None:
        threshold = HIGH_CORRELATION_THRESHOLD
    
    if corr_matrix.empty:
        return []
    
    high_corr_pairs = []
    columns = corr_matrix.columns.tolist()
    
    # 遍历上三角矩阵（避免重复）
    for i in range(len(columns)):
        for j in range(i + 1, len(columns)):
            var1 = columns[i]
            var2 = columns[j]
            corr_val = corr_matrix.iloc[i, j]
            
            if abs(corr_val) >= threshold:
                # 判断相关性强度
                if corr_val > 0:
                    if corr_val >= 0.9:
                        strength = '极强正相关'
                    elif corr_val >= 0.7:
                        strength = '强正相关'
                    else:
                        strength = '中等正相关'
                else:
                    if corr_val <= -0.9:
                        strength = '极强负相关'
                    elif corr_val <= -0.7:
                        strength = '强负相关'
                    else:
                        strength = '中等负相关'
                
                high_corr_pairs.append({
                    'variable1': var1,
                    'variable2': var2,
                    'correlation': float(corr_val),
                    'strength': strength,
                    'is_positive': corr_val > 0
                })
    
    # 按绝对值降序排序
    high_corr_pairs.sort(key=lambda x: abs(x['correlation']), reverse=True)
    
    return high_corr_pairs


def interpret_correlation(corr_value: float) -> Dict[str, Any]:
    """
    解释单个相关系数
    
    功能说明：
    - 将相关系数值转换为人类可读的描述
    - 提供强度和方向的解释
    
    参数：
    :param corr_value: 相关系数值，范围 [-1, 1]
    :return: 包含解释信息的字典
    
    返回示例：
    {
        'value': 0.987,
        'strength': '极强正相关',
        'direction': '正相关',
        'interpretation': '两个变量之间存在极强的正线性关系'
    }
    """
    abs_val = abs(corr_value)
    
    # 确定强度
    if abs_val >= 0.9:
        strength = '极强'
    elif abs_val >= 0.7:
        strength = '强'
    elif abs_val >= 0.5:
        strength = '中等'
    elif abs_val >= 0.3:
        strength = '弱'
    else:
        strength = '几乎无'
    
    # 确定方向
    if corr_value > 0:
        direction = '正相关'
    elif corr_value < 0:
        direction = '负相关'
    else:
        direction = '无相关'
    
    # 生成解释
    if abs_val < 0.3:
        interpretation = '两个变量之间几乎不存在线性关系'
    else:
        interpretation = f"两个变量之间存在{strength}的{direction}线性关系"
    
    return {
        'value': float(corr_value),
        'strength': strength,
        'direction': direction,
        'interpretation': interpretation
    }


def get_correlation_insights(corr_matrix: pd.DataFrame,
                              high_corr_pairs: List[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    生成相关性分析的业务洞察
    
    功能说明：
    - 结合业务知识解释相关性分析结果
    - 识别潜在的业务含义
    
    参数：
    :param corr_matrix: 相关性矩阵
    :param high_corr_pairs: 高度相关变量对列表（可选）
    :return: 包含业务洞察的字典
    """
    if high_corr_pairs is None:
        high_corr_pairs = find_highly_correlated_pairs(corr_matrix)
    
    insights = {
        'total_pairs': len(high_corr_pairs),
        'positive_pairs': 0,
        'negative_pairs': 0,
        'key_insights': [],
        'business_implications': []
    }
    
    for pair in high_corr_pairs:
        if pair['is_positive']:
            insights['positive_pairs'] += 1
        else:
            insights['negative_pairs'] += 1
    
    # 分析具体的业务含义
    for pair in high_corr_pairs:
        var1 = pair['variable1']
        var2 = pair['variable2']
        corr = pair['correlation']
        
        # 销售额与成本的关系
        if (var1 == '销售额' and var2 == '成本') or (var1 == '成本' and var2 == '销售额'):
            insights['key_insights'].append({
                'pair': f"{var1} 与 {var2}",
                'correlation': corr,
                'insight': '销售额与成本高度相关，说明成本随销售额增长，需要关注成本控制效率'
            })
        
        # 销售额与利润的关系
        elif (var1 == '销售额' and var2 == '利润') or (var1 == '利润' and var2 == '销售额'):
            insights['key_insights'].append({
                'pair': f"{var1} 与 {var2}",
                'correlation': corr,
                'insight': '销售额与利润高度相关，说明销售增长直接带动利润增长，这是健康的业务模式' if corr > 0 else '销售额与利润负相关，需要深入分析原因'
            })
        
        # 单价与销量的关系
        elif (var1 == '单价' and var2 == '销量') or (var1 == '销量' and var2 == '单价'):
            insights['key_insights'].append({
                'pair': f"{var1} 与 {var2}",
                'correlation': corr,
                'insight': '单价与销量呈负相关，符合价格需求曲线规律：高单价产品销量较低，低单价产品销量较高' if corr < 0 else '单价与销量正相关，可能存在高端产品需求旺盛'
            })
        
        # 成本与利润率的关系
        elif (var1 == '成本' and var2 == '利润率') or (var1 == '利润率' and var2 == '成本'):
            insights['key_insights'].append({
                'pair': f"{var1} 与 {var2}",
                'correlation': corr,
                'insight': '成本与利润率负相关，说明成本控制对利润率至关重要，需要优化成本结构' if corr < 0 else '成本与利润率正相关，可能是高成本高附加值的业务模式'
            })
    
    return insights


def print_correlation_report(df: pd.DataFrame,
                                numeric_columns: List[str] = None,
                                threshold: float = None) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """
    打印相关性分析报告
    
    功能说明：
    - 格式化输出相关性分析结果
    - 包含相关性矩阵和高度相关变量对
    
    参数：
    :param df: 输入的数据框
    :param numeric_columns: 数值列名列表
    :param threshold: 相关性阈值
    :return: (相关性矩阵, 高度相关变量对列表)
    
    输出示例：
    ============================================================
    相关性分析
    ============================================================
    
    相关性矩阵:
           销售额     销量     成本     利润    利润率     单价
    销售额  1.000 -0.669  0.997  0.987 -0.789  0.909
    销量  -0.669  1.000 -0.675 -0.645  0.675 -0.829
    ...
    
    高度相关变量对 (|相关系数| > 0.7):
      销售额 与 成本: 相关系数 = 0.997 (极强正相关)
      销售额 与 利润: 相关系数 = 0.987 (极强正相关)
      销售额 与 利润率: 相关系数 = -0.789 (强负相关)
    ...
    """
    print("\n" + "="*60)
    print("相关性分析")
    print("="*60)
    
    # 计算相关性矩阵
    corr_matrix = calculate_correlation_matrix(df, numeric_columns)
    
    if not corr_matrix.empty:
        print("\n相关性矩阵:")
        print(corr_matrix.round(3))
    else:
        print("\n警告: 无法计算相关性矩阵")
        return pd.DataFrame(), []
    
    # 找出高度相关变量对
    high_corr_pairs = find_highly_correlated_pairs(corr_matrix, threshold)
    
    if high_corr_pairs:
        actual_threshold = threshold if threshold else HIGH_CORRELATION_THRESHOLD
        print(f"\n高度相关变量对 (|相关系数| > {actual_threshold}):")
        
        for pair in high_corr_pairs:
            print(f"  {pair['variable1']} 与 {pair['variable2']}: "
                  f"相关系数 = {pair['correlation']:.3f} ({pair['strength']})")
    else:
        print("\n未发现高度相关的变量对")
    
    # 业务洞察
    print("\n业务洞察:")
    insights = get_correlation_insights(corr_matrix, high_corr_pairs)
    
    print(f"  共发现 {insights['total_pairs']} 对高度相关变量")
    print(f"  正相关: {insights['positive_pairs']} 对")
    print(f"  负相关: {insights['negative_pairs']} 对")
    
    for insight in insights['key_insights']:
        print(f"\n  - {insight['insight']}")
    
    return corr_matrix, high_corr_pairs


# ==================== 模块功能说明 ====================
"""
相关性分析模块 (correlation_analyzer.py) 功能总览：

1. 相关性计算函数
   - calculate_correlation_matrix(): 计算相关性矩阵
   - interpret_correlation(): 解释单个相关系数

2. 变量对分析函数
   - find_highly_correlated_pairs(): 识别高度相关的变量对

3. 业务洞察函数
   - get_correlation_insights(): 生成业务含义解释

4. 报告输出函数
   - print_correlation_report(): 格式化打印完整报告

相关系数解读指南：

Pearson 相关系数范围：[-1, 1]

| 相关系数范围 | 相关性强度 | 说明 |
|-------------|-----------|------|
| 0.9 ~ 1.0 | 极强相关 | 几乎是线性关系 |
| 0.7 ~ 0.9 | 强相关 | 明显的线性关系 |
| 0.5 ~ 0.7 | 中等相关 | 存在线性关系 |
| 0.3 ~ 0.5 | 弱相关 | 线性关系较弱 |
| -0.3 ~ 0.3 | 几乎无相关 | 无线性关系 |

常见业务场景中的相关性：

1. 销售额 vs 成本：
   - 强正相关：正常的业务模式，成本随销售增长
   - 关注：成本增长是否超过销售额增长？

2. 销售额 vs 利润：
   - 强正相关：健康的业务，销售带动利润
   - 负相关或弱相关：需要警惕，可能成本控制问题

3. 单价 vs 销量：
   - 通常负相关：价格需求曲线
   - 正相关异常：高端市场特殊情况

4. 成本 vs 利润率：
   - 通常负相关：成本越高，利润率越低
   - 成本优化是提升利润率的关键

使用建议：
- 相关性 ≠ 因果性：需要结合业务知识判断
- 关注强相关变量：可能存在业务逻辑关系
- 异常相关：可能揭示问题或机会
"""
