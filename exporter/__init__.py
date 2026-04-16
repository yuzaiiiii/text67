# -*- coding: utf-8 -*-
"""
数据导出模块包 (Exporter Package)

职责：
- 数据持久化：将处理后的数据保存到文件
- 报告生成：生成分析报告
- 图表导出：保存可视化图表

模块结构：
- data_exporter.py: 数据持久化（CSV、Excel等格式）
- report_generator.py: 分析报告生成（文本、HTML等格式）

使用方式：
from exporter import data_exporter, report_generator

# 或者直接导入具体函数
from exporter.data_exporter import save_processed_data
from exporter.report_generator import generate_analysis_report
"""

# 导出子模块
from . import data_exporter
from . import report_generator

# 导出常用函数
from .data_exporter import (
    save_processed_data,
    save_to_csv,
    save_to_excel,
    load_saved_data
)

from .report_generator import (
    generate_analysis_report,
    save_report_to_file,
    create_report_summary
)

__all__ = [
    # 子模块
    'data_exporter',
    'report_generator',
    # data_exporter 函数
    'save_processed_data',
    'save_to_csv',
    'save_to_excel',
    'load_saved_data',
    # report_generator 函数
    'generate_analysis_report',
    'save_report_to_file',
    'create_report_summary',
]
