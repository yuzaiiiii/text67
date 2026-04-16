import matplotlib
matplotlib.use('Agg')

SAMPLE_DATA = """日期,产品类别,销售额,销量,成本
2025-01-01,电子产品,12500,25,7500
2025-01-02,服装鞋帽,8300,41,4980
2025-01-03,食品饮料,5200,130,2600
2025-01-04,电子产品,15600,31,9400
2025-01-05,家居用品,7100,22,3550
2025-01-06,服装鞋帽,9400,47,5640
2025-01-07,食品饮料,6100,152,3050
2025-01-08,电子产品,14200,28,8500"""

CHART_CONFIG = {
    'figsize': (10, 7),
    'dpi': 150,
    'facecolor': 'white',
    'bbox_inches': 'tight',
    'title_fontsize': 14,
    'label_fontsize': 11,
    'tick_fontsize': 10
}

COLORS = {
    'blue': '#4A90E2',
    'green': '#50C878',
    'red': '#FF6B6B',
    'yellow': '#FFD93D'
}

CHART_COLORS = list(COLORS.values())

FONT_CONFIG = {
    'font.sans-serif': ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS'],
    'axes.unicode_minus': False
}

CHARTS = [
    {
        'name': '类别销售额对比',
        'type': 'bar',
        'filename': 'chart_01_类别销售额对比.png',
        'title': '各产品类别销售额对比'
    },
    {
        'name': '销售利润趋势',
        'type': 'line',
        'filename': 'chart_02_销售利润趋势.png',
        'title': '销售额与利润趋势分析'
    },
    {
        'name': '销量占比饼图',
        'type': 'pie',
        'filename': 'chart_03_销量占比饼图.png',
        'title': '各产品类别销量占比'
    },
    {
        'name': '相关性分析',
        'type': 'scatter',
        'filename': 'chart_04_相关性分析.png',
        'title': '销量与销售额相关性分析'
    }
]

ANALYSIS_METRICS = {
    '销售额': ['sum', 'mean', 'max', 'min'],
    '销量': ['sum', 'mean', 'max', 'min'],
    '成本': ['sum', 'mean'],
    '利润': ['sum', 'mean']
}
