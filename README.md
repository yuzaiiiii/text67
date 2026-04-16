# 销售数据分析系统

一个简洁直观的销售数据分析工具，基于 **pandas + matplotlib** 实现。

---

## 快速开始

```bash
python main.py
```

---

## 功能特点

| 功能 | 说明 |
|------|------|
| 数据加载 | 从 CSV 文件读取数据，自动处理缺失值和重复值 |
| 特征工程 | 自动计算利润、利润率、单价、环比增长率等 |
| 数据分析 | 统计分析、类别分析、相关性分析、时间序列分析 |
| 可视化 | 柱状图、折线图（双Y轴）、饼图自动生成 |
| 数据持久化 | 保存处理后的数据、分析报告、图表 |

---

## 项目结构

```
project/
├── main.py           # 主执行脚本
├── analysis.py       # 数据分析模块
├── visualization.py  # 可视化模块
├── exporter.py       # 数据导出模块
├── data.csv          # 原始数据
└── output/           # 输出目录
    ├── processed_data.csv
    ├── analysis_report.txt
    ├── analysis_summary.txt
    ├── category_sales_bar.png
    ├── daily_sales_line.png
    └── sales_pie.png
```

---

## 模块说明

### main.py - 主执行脚本
整合所有模块，执行完整的数据分析流程：
1. `load_and_clean_data()` - 数据加载与清洗
2. `feature_engineering()` - 特征工程
3. `run_analysis()` - 执行所有分析
4. `generate_visualizations()` - 生成可视化图表
5. `save_results()` - 保存结果

### analysis.py - 数据分析模块
包含5个核心分析函数：
| 函数 | 功能 |
|------|------|
| `basic_stats()` | 描述性统计和最值分析 |
| `category_analysis()` | 按产品类别分组统计 |
| `correlation_analysis()` | 相关性矩阵和高度相关变量对 |
| `time_series_analysis()` | 每日趋势和增长率分析 |
| `generate_insights()` | 业务洞察和建议 |

### visualization.py - 可视化模块
| 函数 | 图表类型 | 用途 |
|------|----------|------|
| `plot_bar()` | 横向柱状图 | 类别对比、排名展示 |
| `plot_line()` | 折线图（支持双Y轴） | 趋势分析 |
| `plot_pie()` | 环形饼图 | 占比分析 |
| `generate_all_charts()` | 一键生成所有图表 | 批量处理 |

### exporter.py - 数据导出模块
| 函数 | 功能 |
|------|------|
| `save_data()` | 保存处理后的数据为 CSV |
| `generate_report()` | 生成详细分析报告 |
| `generate_summary()` | 生成报告摘要 |
| `save_report()` | 保存报告到文件 |

---

## 输出文件说明

运行 `python main.py` 后，`output/` 目录下会生成：

| 文件名 | 内容 |
|--------|------|
| `processed_data.csv` | 处理后的数据，包含衍生字段 |
| `analysis_report.txt` | 详细的分析报告 |
| `analysis_summary.txt` | 精简版报告摘要 |
| `category_sales_bar.png` | 各产品类别销售额对比（柱状图） |
| `daily_sales_line.png` | 每日销售额与销量趋势（折线图） |
| `sales_pie.png` | 各产品类别销售额占比（饼图） |

---

## 数据格式要求

原始数据 `data.csv` 应包含以下列：

| 列名 | 类型 | 说明 |
|------|------|------|
| 日期 | 日期字符串 | 如 '2025-01-01' |
| 产品类别 | 字符串 | 如 '电子产品' |
| 销售额 | 数值 | 金额 |
| 销量 | 数值 | 数量 |
| 成本 | 数值 | 成本金额 |

---

## 示例运行效果

```
============================================================
                          销售数据分析系统
============================================================
工作目录: E:\project
开始时间: 2025-04-16 16:00:00
============================================================

==================================================
【数据加载与清洗】
==================================================
加载成功: 8 条记录, 5 个字段
未发现缺失值
未发现重复值

...

--------------------------------------------------
【输出文件汇总】
--------------------------------------------------
  [OK] 处理后的数据:
    output\processed_data.csv
  [OK] 详细分析报告:
    output\analysis_report.txt
  [OK] 报告摘要:
    output\analysis_summary.txt

  [OK] 图表文件:
    output\category_sales_bar.png
    output\daily_sales_line.png
    output\sales_pie.png

============================================================
                          数据分析完成！
结束时间: 2025-04-16 16:00:01
============================================================
```

---

## 扩展说明

### 添加新的数据源
在 `load_and_clean_data()` 函数中添加对其他格式（Excel、数据库）的支持。

### 自定义分析
在 `analysis.py` 中添加新的分析函数，然后在 `run_all_analysis()` 中调用。

### 自定义图表
在 `visualization.py` 中添加新的绘图函数，然后在 `generate_all_charts()` 中调用。

---

## 依赖

```bash
pip install pandas matplotlib numpy
```

---

## 许可证

MIT License
