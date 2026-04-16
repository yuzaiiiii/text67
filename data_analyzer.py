import pandas as pd
from config import ANALYSIS_METRICS

class DataAnalyzer:
    def __init__(self, df=None):
        self.df = df
        self.analysis_results = {}

    def set_dataframe(self, df):
        self.df = df
        return self

    def basic_statistics(self):
        if self.df is None:
            return None
        
        print("  [3.1] 执行基础统计分析...")
        
        numeric_cols = self.df.select_dtypes(include=['number']).columns
        stats = self.df[numeric_cols].describe().round(2)
        
        self.analysis_results['基础统计'] = {
            '统计摘要': stats.to_dict(),
            '数值列': list(numeric_cols),
            '总行数': len(self.df)
        }
        
        print("  [3.2] 基础统计分析完成")
        return stats

    def category_analysis(self, group_col='产品类别', metrics=None):
        if self.df is None:
            return None
        
        if metrics is None:
            metrics = ANALYSIS_METRICS
        
        print("  [3.3] 执行产品类别汇总分析...")
        
        category_stats = self.df.groupby(group_col).agg(metrics).round(2)
        
        top_sales_category = self.df.groupby(group_col)['销售额'].sum().idxmax()
        top_sales_value = self.df.groupby(group_col)['销售额'].sum().max()
        
        top_volume_category = self.df.groupby(group_col)['销量'].sum().idxmax()
        top_volume_value = self.df.groupby(group_col)['销量'].sum().max()
        
        def calc_profit_rate(x):
            return (x['利润'].sum() / x['销售额'].sum() * 100).round(2)
        
        profit_rates = self.df.groupby(group_col).apply(calc_profit_rate)
        top_profit_category = profit_rates.idxmax()
        top_profit_rate = profit_rates.max()
        
        self.analysis_results['类别分析'] = {
            '汇总统计': category_stats.to_dict(),
            '销售额最高类别': top_sales_category,
            '销售额最高值': top_sales_value,
            '销量最高类别': top_volume_category,
            '销量最高值': top_volume_value,
            '利润率最高类别': top_profit_category,
            '利润率最高值': top_profit_rate
        }
        
        print(f"  [3.4] 类别分析完成")
        return category_stats

    def correlation_analysis(self, columns=None):
        if self.df is None:
            return None
        
        if columns is None:
            columns = ['销售额', '销量', '成本', '利润']
        
        print("  [3.5] 执行相关性分析...")
        
        corr_matrix = self.df[columns].corr().round(4)
        
        sales_vol_corr = corr_matrix.loc['销售额', '销量']
        sales_profit_corr = corr_matrix.loc['销售额', '利润']
        
        def interpret_correlation(corr):
            abs_corr = abs(corr)
            if abs_corr > 0.7:
                return '强正相关' if corr > 0 else '强负相关'
            elif abs_corr > 0.3:
                return '中等正相关' if corr > 0 else '中等负相关'
            else:
                return '弱相关'
        
        sales_vol_interpret = interpret_correlation(sales_vol_corr)
        sales_profit_interpret = interpret_correlation(sales_profit_corr)
        
        self.analysis_results['相关性分析'] = {
            '相关矩阵': corr_matrix.to_dict(),
            '销售额与销量相关系数': sales_vol_corr,
            '销售额与销量相关性': sales_vol_interpret,
            '销售额与利润相关系数': sales_profit_corr,
            '销售额与利润相关性': sales_profit_interpret
        }
        
        print("  [3.6] 相关性分析完成")
        return corr_matrix

    def trend_analysis(self, date_col='日期'):
        if self.df is None:
            return None
        
        print("  [3.7] 执行销售趋势分析...")
        
        date_range = {
            '开始日期': self.df[date_col].min().strftime('%Y-%m-%d'),
            '结束日期': self.df[date_col].max().strftime('%Y-%m-%d'),
            '天数': self.df[date_col].nunique()
        }
        
        totals = {
            '总销售额': self.df['销售额'].sum(),
            '总销量': self.df['销量'].sum(),
            '总成本': self.df['成本'].sum(),
            '总利润': self.df['利润'].sum()
        }
        
        averages = {
            '平均日销售额': round(self.df['销售额'].mean(), 2),
            '平均单价': round(totals['总销售额'] / totals['总销量'], 2),
            '平均毛利率': round(totals['总利润'] / totals['总销售额'] * 100, 2)
        }
        
        daily_stats = self.df.groupby(date_col).agg({
            '销售额': 'sum',
            '利润': 'sum',
            '销量': 'sum'
        }).round(2)
        
        self.analysis_results['趋势分析'] = {
            '日期范围': date_range,
            '汇总数据': totals,
            '平均数据': averages,
            '每日统计': daily_stats.to_dict()
        }
        
        print("  [3.8] 趋势分析完成")
        return {
            '日期范围': date_range,
            '汇总数据': totals,
            '平均数据': averages
        }

    def get_analysis_results(self):
        return self.analysis_results

    def get_summary_report(self):
        if not self.analysis_results:
            return "未执行分析"
        
        report = []
        report.append("\n" + "=" * 60)
        report.append("数据分析报告")
        report.append("=" * 60)
        
        if '趋势分析' in self.analysis_results:
            trend = self.analysis_results['趋势分析']
            report.append("\n【销售数据汇总】")
            report.append("-" * 60)
            report.append(f"日期范围: {trend['日期范围']['开始日期']} 至 {trend['日期范围']['结束日期']}")
            report.append(f"总销售额: {trend['汇总数据']['总销售额']:,.0f} 元")
            report.append(f"总销量: {trend['汇总数据']['总销量']} 件")
            report.append(f"总利润: {trend['汇总数据']['总利润']:,.0f} 元")
            report.append(f"平均毛利率: {trend['平均数据']['平均毛利率']:.2f}%")
            report.append(f"平均单价: {trend['平均数据']['平均单价']:.2f} 元")
        
        if '类别分析' in self.analysis_results:
            cat = self.analysis_results['类别分析']
            report.append("\n【类别排名】")
            report.append("-" * 60)
            report.append(f"销售额最高类别: {cat['销售额最高类别']} ({cat['销售额最高值']:,.0f}元)")
            report.append(f"销量最高类别: {cat['销量最高类别']} ({cat['销量最高值']}件)")
            report.append(f"利润率最高类别: {cat['利润率最高类别']} ({cat['利润率最高值']:.2f}%)")
        
        if '相关性分析' in self.analysis_results:
            corr = self.analysis_results['相关性分析']
            report.append("\n【相关性分析结论】")
            report.append("-" * 60)
            report.append(f"销售额与销量: {corr['销售额与销量相关系数']:.4f} ({corr['销售额与销量相关性']})")
            report.append(f"销售额与利润: {corr['销售额与利润相关系数']:.4f} ({corr['销售额与利润相关性']})")
        
        report.append("\n" + "=" * 60)
        report.append("报告结束")
        report.append("=" * 60)
        
        return "\n".join(report)

    def get_dataframe(self):
        return self.df
