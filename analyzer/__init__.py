# -*- coding: utf-8 -*-
"""
分析模块包 (Analyzer Package)

职责：
- 提供各种数据分析功能的集合
- 封装 pandas 的统计分析能力
- 提供面向业务的分析接口

模块结构：
- basic_stats.py: 基本统计分析（描述性统计、最值分析）
- category_analyzer.py: 产品类别分析（分组统计、排名）
- correlation_analyzer.py: 相关性分析（相关系数、变量关系）
- time_series_analyzer.py: 时间序列分析（趋势分析、环比）
- insights.py: 数据洞察（业务结论、关键发现）

使用方式：
from analyzer import (
    basic_stats,
    category_analyzer,
    correlation_analyzer,
    time_series_analyzer,
    insights
)

# 或者直接导入具体函数
from analyzer.basic_stats import calculate_basic_statistics
"""

# 导出子模块，方便外部使用
from . import basic_stats
from . import category_analyzer
from . import correlation_analyzer
from . import time_series_analyzer
from . import insights

# 也可以导出常用函数，提供便捷的访问方式
from .basic_stats import (
    calculate_basic_statistics,
    analyze_extreme_values,
    print_basic_stats_report
)

from .category_analyzer import (
    analyze_by_category,
    rank_categories_by_sales,
    rank_categories_by_margin,
    print_category_analysis_report
)

from .correlation_analyzer import (
    calculate_correlation_matrix,
    find_highly_correlated_pairs,
    print_correlation_report
)

from .time_series_analyzer import (
    analyze_daily_trend,
    calculate_growth_rates,
    print_time_series_report
)

from .insights import (
    generate_key_insights,
    print_insights_report,
    get_summary_metrics
)

__all__ = [
    # 子模块
    'basic_stats',
    'category_analyzer',
    'correlation_analyzer',
    'time_series_analyzer',
    'insights',
    # basic_stats 函数
    'calculate_basic_statistics',
    'analyze_extreme_values',
    'print_basic_stats_report',
    # category_analyzer 函数
    'analyze_by_category',
    'rank_categories_by_sales',
    'rank_categories_by_margin',
    'print_category_analysis_report',
    # correlation_analyzer 函数
    'calculate_correlation_matrix',
    'find_highly_correlated_pairs',
    'print_correlation_report',
    # time_series_analyzer 函数
    'analyze_daily_trend',
    'calculate_growth_rates',
    'print_time_series_report',
    # insights 函数
    'generate_key_insights',
    'print_insights_report',
    'get_summary_metrics',
]
