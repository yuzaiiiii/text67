# -*- coding: utf-8 -*-
"""
数据持久化模块 (Data Exporter Module)

职责：
- 将处理后的数据保存到文件
- 支持多种数据格式（CSV、Excel等）
- 从文件加载已保存的数据
- 管理数据版本和历史

与其他模块的关系：
- 从 transformer 或其他分析模块接收处理后的数据
- 为后续分析或备份提供数据持久化
- 支持数据的重复使用

设计原则：
- 统一的编码处理（解决中文问题）
- 多种格式支持
- 完善的错误处理
- 数据验证
"""

import pandas as pd
import numpy as np
import os
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime

from config import (
    DEFAULT_ENCODING,
    CSV_ENCODING,
    OUTPUT_DIR,
    OUTPUT_PROCESSED_DATA,
)


def ensure_output_directory(output_dir: str = None) -> str:
    """
    确保输出目录存在
    
    功能说明：
    - 检查输出目录是否存在
    - 如果不存在则创建
    - 返回完整的目录路径
    
    参数：
    :param output_dir: 输出目录路径，如果为 None 则使用默认配置
    :return: 输出目录的绝对路径
    
    使用示例：
    >>> output_path = ensure_output_directory('output')
    >>> print(f"输出目录: {output_path}")
    """
    if output_dir is None:
        # 使用脚本所在目录的相对路径
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # 向上两级找到项目根目录
        project_root = os.path.dirname(os.path.dirname(script_dir))
        output_dir = os.path.join(project_root, OUTPUT_DIR)
    
    # 转换为绝对路径
    output_dir = os.path.abspath(output_dir)
    
    # 确保目录存在
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"创建输出目录: {output_dir}")
    
    return output_dir


def save_to_csv(df: pd.DataFrame,
                file_path: str,
                encoding: str = None,
                index: bool = False,
                **kwargs) -> bool:
    """
    将数据保存为 CSV 格式
    
    功能说明：
    - 统一的编码处理（使用 utf-8-sig 确保 Excel 正确读取中文）
    - 支持自定义参数
    - 完善的错误处理
    
    参数：
    :param df: 要保存的数据框
    :param file_path: 保存路径
    :param encoding: 编码格式，默认使用配置中的 CSV_ENCODING
    :param index: 是否保存索引列，默认 False
    :param kwargs: 其他传递给 pandas.to_csv 的参数
    :return: 是否成功保存
    
    编码说明：
    - utf-8-sig: 带 BOM 的 UTF-8，Excel 可以正确识别中文
    - utf-8: 标准 UTF-8，某些软件可能需要指定编码
    - gbk: 中文系统默认编码，但不推荐（可能有兼容性问题）
    
    使用示例：
    >>> success = save_to_csv(df, 'output/processed_data.csv')
    >>> if success:
    ...     print("保存成功")
    """
    if encoding is None:
        encoding = CSV_ENCODING
    
    try:
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        # 保存为 CSV
        df.to_csv(
            file_path,
            index=index,
            encoding=encoding,
            **kwargs
        )
        
        print(f"数据已保存至: {file_path}")
        return True
        
    except Exception as e:
        print(f"保存 CSV 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def save_to_excel(df: pd.DataFrame,
                  file_path: str,
                  sheet_name: str = 'Data',
                  index: bool = False,
                  **kwargs) -> bool:
    """
    将数据保存为 Excel 格式
    
    功能说明：
    - 保存为 xlsx 格式
    - 支持多工作表（可选）
    - 自动处理格式
    
    参数：
    :param df: 要保存的数据框
    :param file_path: 保存路径
    :param sheet_name: 工作表名称，默认 'Data'
    :param index: 是否保存索引列，默认 False
    :param kwargs: 其他传递给 pandas.to_excel 的参数
    :return: 是否成功保存
    
    注意：
    - 需要安装 openpyxl 库才能写入 xlsx 文件
    - 如果数据量大，CSV 格式可能更高效
    
    使用示例：
    >>> success = save_to_excel(df, 'output/processed_data.xlsx')
    >>> if success:
    ...     print("保存成功")
    """
    try:
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        # 保存为 Excel
        df.to_excel(
            file_path,
            sheet_name=sheet_name,
            index=index,
            **kwargs
        )
        
        print(f"数据已保存至: {file_path}")
        return True
        
    except ImportError:
        print("错误: 需要安装 openpyxl 库才能保存 Excel 文件")
        print("请运行: pip install openpyxl")
        return False
    except Exception as e:
        print(f"保存 Excel 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def load_saved_data(file_path: str,
                    encoding: str = None,
                    **kwargs) -> Optional[pd.DataFrame]:
    """
    加载已保存的数据
    
    功能说明：
    - 根据文件扩展名自动判断格式
    - 支持 CSV 和 Excel 格式
    - 统一的编码处理
    
    参数：
    :param file_path: 文件路径
    :param encoding: 编码格式（仅适用于 CSV）
    :param kwargs: 其他传递给读取函数的参数
    :return: 加载的数据框，如果失败返回 None
    
    使用示例：
    >>> df = load_saved_data('output/processed_data.csv')
    >>> if df is not None:
    ...     print(f"加载了 {len(df)} 条记录")
    """
    if not os.path.exists(file_path):
        print(f"错误: 文件不存在: {file_path}")
        return None
    
    # 获取文件扩展名
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()
    
    try:
        if ext == '.csv':
            if encoding is None:
                encoding = CSV_ENCODING
            df = pd.read_csv(file_path, encoding=encoding, **kwargs)
            print(f"从 CSV 加载数据: {file_path}")
            return df
            
        elif ext in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path, **kwargs)
            print(f"从 Excel 加载数据: {file_path}")
            return df
            
        else:
            print(f"警告: 不支持的文件格式: {ext}")
            return None
            
    except Exception as e:
        print(f"加载数据失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def save_processed_data(df: pd.DataFrame,
                        output_dir: str = None,
                        filename: str = None,
                        format: str = 'csv') -> Optional[str]:
    """
    保存处理后的数据（便捷函数）
    
    功能说明：
    - 整合了目录创建、路径构建、格式选择
    - 提供一站式的数据保存方案
    
    参数：
    :param df: 要保存的数据框
    :param output_dir: 输出目录
    :param filename: 文件名（不含扩展名）
    :param format: 保存格式，可选 'csv' 或 'excel'
    :return: 保存的文件路径，如果失败返回 None
    
    使用示例：
    >>> saved_path = save_processed_data(df, format='csv')
    >>> print(f"数据保存至: {saved_path}")
    """
    # 确保输出目录
    output_dir = ensure_output_directory(output_dir)
    
    # 设置默认文件名
    if filename is None:
        filename = OUTPUT_PROCESSED_DATA.replace('.csv', '')
    
    # 构建完整路径
    if format.lower() == 'csv':
        file_path = os.path.join(output_dir, f"{filename}.csv")
        success = save_to_csv(df, file_path)
    elif format.lower() in ['excel', 'xlsx']:
        file_path = os.path.join(output_dir, f"{filename}.xlsx")
        success = save_to_excel(df, file_path)
    else:
        print(f"错误: 不支持的格式: {format}")
        return None
    
    return file_path if success else None


def save_data_with_timestamp(df: pd.DataFrame,
                             output_dir: str = None,
                             prefix: str = 'data',
                             format: str = 'csv') -> Optional[str]:
    """
    带时间戳保存数据（用于版本管理）
    
    功能说明：
    - 在文件名中添加时间戳
    - 便于数据版本管理和历史追溯
    - 避免覆盖之前的数据
    
    参数：
    :param df: 要保存的数据框
    :param output_dir: 输出目录
    :param prefix: 文件名前缀
    :param format: 保存格式
    :return: 保存的文件路径
    
    文件名格式：
    - {prefix}_YYYYMMDD_HHMMSS.{ext}
    - 例如: data_20250115_143022.csv
    
    使用示例：
    >>> saved_path = save_data_with_timestamp(df, prefix='sales')
    >>> print(f"带时间戳的数据保存至: {saved_path}")
    """
    # 生成时间戳
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{prefix}_{timestamp}"
    
    return save_processed_data(df, output_dir, filename, format)


def validate_saved_data(file_path: str) -> Dict[str, Any]:
    """
    验证已保存的数据
    
    功能说明：
    - 检查文件是否存在
    - 尝试加载数据
    - 检查数据完整性
    
    参数：
    :param file_path: 文件路径
    :return: 验证结果字典
    
    返回示例：
    {
        'exists': True,
        'loadable': True,
        'row_count': 100,
        'column_count': 8,
        'columns': ['日期', '销售额', ...],
        'error': None
    }
    """
    result = {
        'exists': False,
        'loadable': False,
        'row_count': 0,
        'column_count': 0,
        'columns': [],
        'error': None
    }
    
    # 检查文件是否存在
    if not os.path.exists(file_path):
        result['error'] = f"文件不存在: {file_path}"
        return result
    
    result['exists'] = True
    
    # 尝试加载数据
    df = load_saved_data(file_path)
    
    if df is None:
        result['error'] = "无法加载数据"
        return result
    
    result['loadable'] = True
    result['row_count'] = len(df)
    result['column_count'] = len(df.columns)
    result['columns'] = list(df.columns)
    
    return result


# ==================== 模块功能说明 ====================
"""
数据持久化模块 (data_exporter.py) 功能总览：

1. 目录管理函数
   - ensure_output_directory(): 确保输出目录存在

2. 数据保存函数
   - save_to_csv(): 保存为 CSV 格式
   - save_to_excel(): 保存为 Excel 格式
   - save_processed_data(): 便捷的数据保存函数
   - save_data_with_timestamp(): 带时间戳保存（版本管理）

3. 数据加载函数
   - load_saved_data(): 加载已保存的数据

4. 数据验证函数
   - validate_saved_data(): 验证已保存的数据

编码处理策略：

CSV 编码：
- 默认使用 utf-8-sig 编码
- 带 BOM 的 UTF-8 确保 Excel 正确显示中文
- 比 gbk 编码更具跨平台兼容性

Excel 格式：
- 自动处理中文编码
- 支持多工作表
- 需要 openpyxl 库

版本管理策略：

普通保存：
- 覆盖同名文件
- 适用于最新数据

带时间戳保存：
- 每次保存生成新文件
- 文件名格式: prefix_YYYYMMDD_HHMMSS.ext
- 适用于需要保留历史版本的场景

使用建议：

日常使用：
- 使用 save_processed_data() 保存处理后的数据
- 使用 load_saved_data() 加载数据

版本管理：
- 使用 save_data_with_timestamp() 保存重要数据版本
- 便于回溯和对比分析

数据验证：
- 在加载数据前使用 validate_saved_data() 检查
- 确保数据完整性
"""
