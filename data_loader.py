# -*- coding: utf-8 -*-
"""
数据加载模块 (Data Loader Module)

职责：
- 从各种数据源加载原始数据
- 执行基础的数据清洗（缺失值、重复值处理）
- 验证数据结构和格式
- 提供数据质量报告

与其他模块的关系：
- 上游：数据源（CSV文件、数据库等）
- 下游：transformer.py（特征工程）、analyzer 模块（数据分析）

职责划分说明：
【本模块负责】
- 数据加载：从文件/数据库读取数据
- 基础清洗：缺失值处理、重复值删除
- 数据验证：检查必要列是否存在
- 质量报告：提供数据质量概览

【其他模块负责】
- 特征工程：transformer.py（计算利润、利润率、单价等衍生字段）
- 数据类型转换：transformer.py（日期格式转换等）
- 数据分析：analyzer 包中的各个模块
- 数据持久化：exporter 包中的模块

设计原则：
- 单一职责：只负责数据加载和基础清洗
- 防御性编程：完善的错误处理
- 可追溯性：记录数据加载和清洗过程
"""

import pandas as pd
import numpy as np
import os
from typing import Dict, Any, List, Tuple, Optional

from config import (
    CSV_ENCODING,
    COL_DATE,
    COL_CATEGORY,
    COL_SALES,
    COL_QUANTITY,
    COL_COST,
)


def load_from_csv(file_path: str,
                  encoding: str = None,
                  **kwargs) -> Optional[pd.DataFrame]:
    """
    从 CSV 文件加载数据
    
    功能说明：
    - 从指定路径读取 CSV 文件
    - 处理编码问题（默认使用 utf-8-sig）
    - 提供详细的加载信息
    
    参数：
    :param file_path: CSV 文件路径
    :param encoding: 编码格式，默认使用配置中的 CSV_ENCODING
    :param kwargs: 其他传递给 pandas.read_csv 的参数
    :return: 加载的数据框，如果失败返回 None
    
    编码说明：
    - utf-8-sig: 带 BOM 的 UTF-8，Excel 可以正确识别中文
    - 推荐用于中文数据的 CSV 文件
    
    使用示例：
    >>> df = load_from_csv('data.csv')
    >>> if df is not None:
    ...     print(f"加载了 {len(df)} 条记录")
    """
    if encoding is None:
        encoding = CSV_ENCODING
    
    # 检查文件是否存在
    if not os.path.exists(file_path):
        print(f"错误: 文件不存在: {file_path}")
        return None
    
    try:
        # 读取 CSV 文件
        df = pd.read_csv(
            file_path,
            encoding=encoding,
            **kwargs
        )
        
        print(f"数据加载成功:")
        print(f"  - 文件路径: {file_path}")
        print(f"  - 记录数: {len(df)} 条")
        print(f"  - 字段数: {len(df.columns)} 个")
        
        return df
        
    except UnicodeDecodeError:
        print(f"错误: 编码问题，尝试使用其他编码读取")
        # 尝试使用 gbk 编码
        try:
            df = pd.read_csv(file_path, encoding='gbk', **kwargs)
            print(f"使用 gbk 编码加载成功: {len(df)} 条记录")
            return df
        except Exception as e:
            print(f"加载失败: {e}")
            return None
    except Exception as e:
        print(f"加载 CSV 失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def validate_data_structure(df: pd.DataFrame,
                             required_columns: List[str] = None) -> Dict[str, Any]:
    """
    验证数据结构
    
    功能说明：
    - 检查必要的列是否存在
    - 检查数据类型是否合理
    - 生成数据结构验证报告
    
    参数：
    :param df: 要验证的数据框
    :param required_columns: 必要的列名列表
    :return: 验证结果字典
    
    返回示例：
    {
        'valid': True,
        'total_columns': 5,
        'missing_columns': [],
        'available_columns': ['日期', '产品类别', '销售额', '销量', '成本'],
        'data_types': {
            '日期': 'object',
            '销售额': 'int64',
            ...
        },
        'warnings': []
    }
    
    使用示例：
    >>> validation = validate_data_structure(df)
    >>> if validation['valid']:
    ...     print("数据结构验证通过")
    >>> else:
    ...     print(f"缺少列: {validation['missing_columns']}")
    """
    result = {
        'valid': True,
        'total_columns': len(df.columns),
        'missing_columns': [],
        'available_columns': list(df.columns),
        'data_types': {},
        'warnings': []
    }
    
    # 记录各列的数据类型
    for col in df.columns:
        result['data_types'][col] = str(df[col].dtype)
    
    # 如果指定了必要列，检查是否存在
    if required_columns:
        missing = [col for col in required_columns if col not in df.columns]
        result['missing_columns'] = missing
        
        if missing:
            result['valid'] = False
            result['warnings'].append(f"缺少必要的列: {missing}")
    
    # 检查数值列是否为数值类型
    numeric_candidates = [COL_SALES, COL_QUANTITY, COL_COST]
    for col in numeric_candidates:
        if col in df.columns:
            if not pd.api.types.is_numeric_dtype(df[col]):
                result['warnings'].append(
                    f"列 '{col}' 不是数值类型，当前类型: {df[col].dtype}"
                )
    
    return result


def handle_missing_values(df: pd.DataFrame,
                           strategy: str = 'drop',
                           subset: List[str] = None) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    处理缺失值
    
    功能说明：
    - 检测数据中的缺失值
    - 根据指定策略处理缺失值
    - 记录处理过程和结果
    
    参数：
    :param df: 输入的数据框
    :param strategy: 处理策略，可选值：
        - 'drop': 删除包含缺失值的行（默认）
        - 'mean': 用均值填充（仅数值列）
        - 'median': 用中位数填充（仅数值列）
        - 'ffill': 向前填充
        - 'bfill': 向后填充
    :param subset: 要考虑的列子集，None 表示所有列
    :return: (处理后的数据框, 处理报告字典)
    
    处理报告示例：
    {
        'initial_rows': 100,
        'initial_missing': 5,
        'final_rows': 95,
        'removed_rows': 5,
        'strategy': 'drop',
        'details': {...}
    }
    
    使用示例：
    >>> df_cleaned, report = handle_missing_values(df, strategy='drop')
    >>> print(f"删除了 {report['removed_rows']} 行包含缺失值的记录")
    """
    report = {
        'initial_rows': len(df),
        'initial_missing': int(df.isnull().sum().sum()),
        'final_rows': 0,
        'removed_rows': 0,
        'strategy': strategy,
        'details': {}
    }
    
    # 记录各列的缺失值情况
    missing_by_col = df.isnull().sum()
    report['details']['missing_by_column'] = missing_by_col.to_dict()
    
    # 没有缺失值，直接返回
    if report['initial_missing'] == 0:
        print("未发现缺失值")
        report['final_rows'] = len(df)
        return df.copy(), report
    
    print(f"发现 {report['initial_missing']} 个缺失值")
    
    df_result = df.copy()
    
    if strategy == 'drop':
        # 删除包含缺失值的行
        if subset:
            df_result = df_result.dropna(subset=subset)
        else:
            df_result = df_result.dropna()
        
        report['removed_rows'] = report['initial_rows'] - len(df_result)
        print(f"删除了 {report['removed_rows']} 行包含缺失值的记录")
        
    elif strategy in ['mean', 'median']:
        # 用统计量填充（仅数值列）
        numeric_cols = df_result.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            if df_result[col].isnull().any():
                if strategy == 'mean':
                    fill_value = df_result[col].mean()
                else:
                    fill_value = df_result[col].median()
                
                df_result[col] = df_result[col].fillna(fill_value)
                report['details'][col] = f"用{strategy}填充: {fill_value}"
        
        print(f"用{strategy}填充了缺失值")
        
    elif strategy in ['ffill', 'bfill']:
        # 向前/向后填充
        df_result = df_result.fillna(method=strategy)
        print(f"使用{strategy}方式填充了缺失值")
    
    else:
        print(f"警告: 未知的缺失值处理策略: {strategy}，未执行处理")
    
    report['final_rows'] = len(df_result)
    
    return df_result, report


def handle_duplicates(df: pd.DataFrame,
                      subset: List[str] = None,
                      keep: str = 'first') -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    处理重复值
    
    功能说明：
    - 检测数据中的重复记录
    - 删除重复记录
    - 记录处理过程
    
    参数：
    :param df: 输入的数据框
    :param subset: 用于判断重复的列子集，None 表示所有列
    :param keep: 保留哪条记录：
        - 'first': 保留第一条（默认）
        - 'last': 保留最后一条
        - False: 删除所有重复记录
    :return: (处理后的数据框, 处理报告字典)
    
    使用示例：
    >>> df_cleaned, report = handle_duplicates(df)
    >>> print(f"删除了 {report['removed_count']} 条重复记录")
    """
    report = {
        'initial_rows': len(df),
        'duplicate_count': int(df.duplicated(subset=subset).sum()),
        'final_rows': 0,
        'removed_count': 0,
        'keep_strategy': keep
    }
    
    if report['duplicate_count'] == 0:
        print("未发现重复值")
        report['final_rows'] = len(df)
        return df.copy(), report
    
    print(f"发现 {report['duplicate_count']} 条重复记录")
    
    df_result = df.drop_duplicates(subset=subset, keep=keep)
    
    report['removed_count'] = report['initial_rows'] - len(df_result)
    report['final_rows'] = len(df_result)
    
    print(f"删除了 {report['removed_count']} 条重复记录")
    
    return df_result, report


def generate_data_quality_report(df: pd.DataFrame,
                                  validation_result: Dict[str, Any] = None,
                                  missing_report: Dict[str, Any] = None,
                                  duplicate_report: Dict[str, Any] = None) -> str:
    """
    生成数据质量报告
    
    功能说明：
    - 整合所有数据清洗过程的信息
    - 生成人类可读的质量报告
    
    参数：
    :param df: 最终的数据框
    :param validation_result: 数据结构验证结果
    :param missing_report: 缺失值处理报告
    :param duplicate_report: 重复值处理报告
    :return: 数据质量报告文本
    """
    lines = []
    lines.append("="*60)
    lines.append("数据质量报告")
    lines.append("="*60)
    lines.append("")
    
    # 基本信息
    lines.append("【基本信息】")
    lines.append(f"  最终记录数: {len(df)} 条")
    lines.append(f"  字段数: {len(df.columns)} 个")
    lines.append("")
    
    # 字段列表
    lines.append("【字段列表】")
    for col in df.columns:
        lines.append(f"  - {col} ({df[col].dtype})")
    lines.append("")
    
    # 数据验证
    if validation_result:
        lines.append("【数据结构验证】")
        if validation_result['valid']:
            lines.append("  状态: 通过")
        else:
            lines.append("  状态: 未通过")
            lines.append(f"  缺少列: {validation_result['missing_columns']}")
        
        if validation_result['warnings']:
            lines.append("  警告:")
            for warning in validation_result['warnings']:
                lines.append(f"    - {warning}")
        lines.append("")
    
    # 缺失值处理
    if missing_report:
        lines.append("【缺失值处理】")
        lines.append(f"  初始缺失值: {missing_report['initial_missing']} 个")
        lines.append(f"  处理策略: {missing_report['strategy']}")
        if missing_report.get('removed_rows', 0) > 0:
            lines.append(f"  删除行数: {missing_report['removed_rows']} 行")
        lines.append("")
    
    # 重复值处理
    if duplicate_report:
        lines.append("【重复值处理】")
        lines.append(f"  初始重复数: {duplicate_report['duplicate_count']} 条")
        lines.append(f"  删除条数: {duplicate_report['removed_count']} 条")
        lines.append("")
    
    lines.append("="*60)
    
    return "\n".join(lines)


def load_and_clean_data(file_path: str,
                        required_columns: List[str] = None,
                        missing_strategy: str = 'drop',
                        duplicate_subset: List[str] = None,
                        generate_report: bool = True) -> Tuple[Optional[pd.DataFrame], Dict[str, Any]]:
    """
    一站式数据加载和清洗（主函数）
    
    功能说明：
    - 整合数据加载、验证、清洗的完整流程
    - 提供统一的接口
    - 生成完整的数据质量报告
    
    参数：
    :param file_path: 数据文件路径
    :param required_columns: 必要的列名列表
    :param missing_strategy: 缺失值处理策略
    :param duplicate_subset: 重复值判断的列子集
    :param generate_report: 是否生成质量报告
    :return: (处理后的数据框, 处理结果字典)
    
    使用示例：
    >>> df, result = load_and_clean_data('data.csv')
    >>> if df is not None:
    ...     print("数据加载和清洗成功")
    ...     print(result['quality_report'])
    """
    result = {
        'success': False,
        'data': None,
        'validation': None,
        'missing_report': None,
        'duplicate_report': None,
        'quality_report': None
    }
    
    # 1. 加载数据
    print("\n" + "="*60)
    print("数据加载与清洗流程")
    print("="*60)
    
    df = load_from_csv(file_path)
    
    if df is None:
        print("错误: 数据加载失败")
        return None, result
    
    # 2. 验证数据结构
    print("\n--- 数据结构验证 ---")
    validation = validate_data_structure(df, required_columns)
    result['validation'] = validation
    
    if not validation['valid']:
        print(f"警告: 数据结构验证未通过: {validation['missing_columns']}")
    
    # 3. 处理缺失值
    print("\n--- 缺失值处理 ---")
    df, missing_report = handle_missing_values(df, strategy=missing_strategy)
    result['missing_report'] = missing_report
    
    if len(df) == 0:
        print("错误: 处理缺失值后数据为空")
        return None, result
    
    # 4. 处理重复值
    print("\n--- 重复值处理 ---")
    df, duplicate_report = handle_duplicates(df, subset=duplicate_subset)
    result['duplicate_report'] = duplicate_report
    
    if len(df) == 0:
        print("错误: 处理重复值后数据为空")
        return None, result
    
    # 5. 生成质量报告
    if generate_report:
        print("\n--- 生成数据质量报告 ---")
        quality_report = generate_data_quality_report(
            df, validation, missing_report, duplicate_report
        )
        result['quality_report'] = quality_report
        print(quality_report)
    
    result['success'] = True
    result['data'] = df
    
    print("\n数据加载与清洗完成！")
    
    return df, result


# ==================== 模块功能说明 ====================
"""
数据加载模块 (data_loader.py) 功能总览：

1. 数据加载函数
   - load_from_csv(): 从 CSV 文件加载数据

2. 数据验证函数
   - validate_data_structure(): 验证数据结构和必要列

3. 数据清洗函数
   - handle_missing_values(): 处理缺失值（多种策略）
   - handle_duplicates(): 处理重复值

4. 报告生成函数
   - generate_data_quality_report(): 生成数据质量报告

5. 一站式函数
   - load_and_clean_data(): 整合所有步骤的主函数

职责划分原则：

【本模块负责 - 数据加载与基础清洗】
✅ 从文件读取数据
✅ 检测和处理缺失值
✅ 检测和处理重复值
✅ 验证数据结构
✅ 生成数据质量报告

【其他模块负责】
❌ 特征工程（计算利润、利润率等）→ transformer.py
❌ 数据类型转换（日期格式等）→ transformer.py
❌ 数据分析 → analyzer 包
❌ 数据持久化 → exporter 包

这种划分的好处：
1. 单一职责：每个模块只做一件事
2. 可测试：更容易编写单元测试
3. 可维护：修改某部分不影响其他部分
4. 可复用：各个模块可以独立使用
"""
