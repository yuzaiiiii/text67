# -*- coding: utf-8 -*-
"""
配置模块 (Configuration Module)

职责：
- 定义项目中使用的所有常量
- 配置默认参数
- 定义数据列名映射
- 统一管理配置项，便于维护和修改

使用说明：
- 所有模块都可以从这里导入常量，避免硬编码
- 修改配置只需在此处修改，无需修改业务逻辑代码
"""

# ==================== 数据列名常量 (Data Column Constants) ====================
# 定义数据框中使用的列名，统一管理便于维护

# 原始数据列名
COL_DATE = '日期'
COL_CATEGORY = '产品类别'
COL_SALES = '销售额'
COL_QUANTITY = '销量'
COL_COST = '成本'

# 计算衍生的列名
COL_PROFIT = '利润'
COL_PROFIT_MARGIN = '利润率'
COL_UNIT_PRICE = '单价'
COL_SALES_CHANGE = '销售额环比'

# 数值列名列表
NUMERIC_COLUMNS = [COL_SALES, COL_QUANTITY, COL_COST, COL_PROFIT, COL_PROFIT_MARGIN, COL_UNIT_PRICE]

# ==================== 编码配置 (Encoding Configuration) ====================
# 统一管理编码格式，解决中文编码问题

DEFAULT_ENCODING = 'utf-8-sig'
CSV_ENCODING = 'utf-8-sig'
TEXT_ENCODING = 'utf-8'

# ==================== 可视化配置 (Visualization Configuration) ====================
# 图表相关的默认配置

# 默认图表大小
DEFAULT_FIG_SIZE = (10, 6)
LARGE_FIG_SIZE = (12, 8)

# 图表分辨率
DEFAULT_DPI = 300

# 默认颜色主题 (Matplotlib 标准颜色循环)
DEFAULT_COLORS = [
    '#1f77b4',  # 蓝色 - 主色
    '#ff7f0e',  # 橙色 - 强调色
    '#2ca02c',  # 绿色 - 成功色
    '#d62728',  # 红色 - 警告色
    '#9467bd',  # 紫色 - 辅助色
    '#8c564b',  # 棕色
    '#e377c2',  # 粉色
    '#7f7f7f',  # 灰色
]

# 柱状图配置
BAR_CONFIG = {
    'edgecolor': 'black',
    'linewidth': 1,
    'alpha': 0.9
}

# 饼图配置
PIE_CONFIG = {
    'startangle': 90,
    'shadow': False,
    'wedgeprops': {'edgecolor': 'white', 'linewidth': 2},
    'textprops': {'fontsize': 11, 'fontweight': 'medium'}
}

# 折线图配置
LINE_CONFIG = {
    'marker': 'o',
    'markersize': 8,
    'linewidth': 2,
    'alpha': 0.9
}

# ==================== 字体配置 (Font Configuration) ====================
# Windows 系统字体路径

WINDOWS_FONTS = [
    r'C:\Windows\Fonts\simhei.ttf',     # 黑体
    r'C:\Windows\Fonts\msyh.ttc',        # 微软雅黑
    r'C:\Windows\Fonts\simkai.ttf',      # 楷体
    r'C:\Windows\Fonts\simsun.ttc',      # 宋体
]

# 字体名称映射
FONT_NAMES = {
    'simhei': 'SimHei',
    'msyh': 'Microsoft YaHei',
    'simkai': 'KaiTi',
    'simsun': 'SimSun',
}

# ==================== 输出目录配置 (Output Directory Configuration) ====================
# 定义输出文件和目录的名称

OUTPUT_DIR = 'output'

# 输出文件名
OUTPUT_PROCESSED_DATA = 'processed_data.csv'
OUTPUT_ANALYSIS_SUMMARY = 'analysis_summary.txt'
OUTPUT_BAR_CHART = 'category_sales_bar.png'
OUTPUT_LINE_CHART = 'daily_sales_line.png'
OUTPUT_PIE_CHART = 'sales_pie.png'
OUTPUT_SCATTER_CHART = 'sales_scatter.png'

# ==================== 相关性分析阈值 (Correlation Thresholds) ====================
# 定义高度相关的阈值

HIGH_CORRELATION_THRESHOLD = 0.7
MEDIUM_CORRELATION_THRESHOLD = 0.5

# ==================== 产品类别常量 (Category Constants) ====================
# 预定义的产品类别，用于数据验证和分组

VALID_CATEGORIES = [
    '电子产品',
    '服装鞋帽',
    '食品饮料',
    '家居用品'
]

# ==================== 函数说明 (Function Documentation) ====================
"""
配置模块设计原则：

1. 单一职责：此模块只负责配置定义，不包含业务逻辑
2. 统一管理：所有常量集中在此，便于修改和维护
3. 类型安全：使用明确的变量类型（列表、字典、字符串等）
4. 文档化：每个常量都有明确的注释说明用途

常见使用场景：
- from config import COL_DATE, COL_SALES, DEFAULT_COLORS
- 避免在业务代码中硬编码 '日期'、'销售额' 等字符串
- 如需修改列名，只需修改此处，无需查找所有使用位置

扩展建议：
- 可以添加环境变量支持（开发环境/生产环境）
- 可以添加配置文件加载功能（如从 JSON/YAML 加载）
- 可以添加配置验证逻辑（检查配置的有效性）
"""
