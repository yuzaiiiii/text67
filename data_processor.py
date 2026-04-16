import pandas as pd
from io import StringIO
from config import SAMPLE_DATA, ANALYSIS_METRICS

class DataProcessor:
    def __init__(self):
        self.df = None
        self.analysis_results = {}

    def load_data(self, data_string=None, file_path=None):
        print("  [1.1] 加载数据...")
        if file_path:
            self.df = pd.read_csv(file_path)
        elif data_string:
            self.df = pd.read_csv(StringIO(data_string))
        else:
            self.df = pd.read_csv(StringIO(SAMPLE_DATA))
        
        print(f"  [1.2] 成功加载 {len(self.df)} 行，{len(self.df.columns)} 列数据")
        return self.df

    def clean_data(self):
        if self.df is None:
            raise ValueError("请先加载数据")
        
        print("  [2.1] 数据清洗开始...")
        
        print("  [2.2] 转换日期格式...")
        self.df['日期'] = pd.to_datetime(self.df['日期'])
        
        print("  [2.3] 计算利润字段...")
        self.df['利润'] = self.df['销售额'] - self.df['成本']
        
        print("  [2.4] 数据质量检查...")
        missing_count = self.df.isnull().sum().sum()
        duplicate_count = self.df.duplicated().sum()
        
        if missing_count == 0:
            print("        OK 无缺失值")
        else:
            print(f"        WARNING 发现 {missing_count} 个缺失值")
        
        if duplicate_count == 0:
            print("        OK 无重复行")
        else:
            print(f"        WARNING 发现 {duplicate_count} 行重复数据")
        
        print("  [2.5] 数据清洗完成")
        return self.df

    def run_basic_analysis(self):
        if self.df is None:
            raise ValueError("请先加载数据")
        
        print("  [3.1] 基础统计分析...")
        
        numeric_cols = self.df.select_dtypes(include=['number']).columns
        basic_stats = self.df[numeric_cols].describe().round(2)
        
        self.analysis_results['基础统计'] = basic_stats
        print("  [3.2] 基础统计完成")
        return basic_stats

    def run_category_analysis(self, group_col='产品类别'):
        if self.df is None:
            raise ValueError("请先加载数据")
        
        print("  [3.3] 类别汇总分析...")
        
        category_stats = self.df.groupby(group_col).agg(ANALYSIS_METRICS).round(2)
        
        sales_by_cat = self.df.groupby(group_col)['销售额'].sum()
        volume_by_cat = self.df.groupby(group_col)['销量'].sum()
        
        def profit_rate(x):
            return (x['利润'].sum() / x['销售额'].sum() * 100).round(2)
        
        profit_rates = self.df.groupby(group_col).apply(profit_rate)
        
        self.analysis_results['类别统计'] = category_stats
        self.analysis_results['类别汇总'] = {
            '销售额最高': {'类别': sales_by_cat.idxmax(), '值': sales_by_cat.max()},
            '销量最高': {'类别': volume_by_cat.idxmax(), '值': volume_by_cat.max()},
            '利润率最高': {'类别': profit_rates.idxmax(), '值': profit_rates.max()}
        }
        
        print("  [3.4] 类别分析完成")
        return category_stats

    def run_correlation_analysis(self, columns=None):
        if self.df is None:
            raise ValueError("请先加载数据")
        
        if columns is None:
            columns = ['销售额', '销量', '成本', '利润']
        
        print("  [3.5] 相关性分析...")
        
        corr_matrix = self.df[columns].corr().round(4)
        
        def interpret(corr):
            abs_c = abs(corr)
            if abs_c > 0.7:
                return '强正相关' if corr > 0 else '强负相关'
            elif abs_c > 0.3:
                return '中等正相关' if corr > 0 else '中等负相关'
            return '弱相关'
        
        sales_vol_corr = corr_matrix.loc['销售额', '销量']
        sales_profit_corr = corr_matrix.loc['销售额', '利润']
        
        self.analysis_results['相关矩阵'] = corr_matrix
        self.analysis_results['相关性解读'] = {
            '销售额与销量': {'系数': sales_vol_corr, '解读': interpret(sales_vol_corr)},
            '销售额与利润': {'系数': sales_profit_corr, '解读': interpret(sales_profit_corr)}
        }
        
        print("  [3.6] 相关性分析完成")
        return corr_matrix

    def run_trend_analysis(self, date_col='日期'):
        if self.df is None:
            raise ValueError("请先加载数据")
        
        print("  [3.7] 趋势分析...")
        
        self.analysis_results['趋势数据'] = {
            '日期范围': {
                '开始': self.df[date_col].min().strftime('%Y-%m-%d'),
                '结束': self.df[date_col].max().strftime('%Y-%m-%d')
            },
            '汇总': {
                '总销售额': self.df['销售额'].sum(),
                '总销量': self.df['销量'].sum(),
                '总成本': self.df['成本'].sum(),
                '总利润': self.df['利润'].sum()
            },
            '均值': {
                '日均销售额': round(self.df['销售额'].mean(), 2),
                '平均单价': round(self.df['销售额'].sum() / self.df['销量'].sum(), 2),
                '平均毛利率': round(self.df['利润'].sum() / self.df['销售额'].sum() * 100, 2)
            }
        }
        
        print("  [3.8] 趋势分析完成")
        return self.analysis_results['趋势数据']

    def run_full_analysis(self):
        if self.df is None:
            raise ValueError("请先加载数据")
        
        self.run_basic_analysis()
        self.run_category_analysis()
        self.run_correlation_analysis()
        self.run_trend_analysis()
        
        return self.analysis_results

    def get_dataframe(self):
        return self.df

    def get_results(self):
        return self.analysis_results

    def print_summary(self):
        if not self.analysis_results:
            print("未执行分析")
            return
        
        print("\n" + "=" * 60)
        print("数据分析摘要")
        print("=" * 60)
        
        if '趋势数据' in self.analysis_results:
            t = self.analysis_results['趋势数据']
            print(f"\n【数据概览】")
            print(f"  日期范围: {t['日期范围']['开始']} 至 {t['日期范围']['结束']}")
            print(f"  总销售额: {t['汇总']['总销售额']:,.0f} 元")
            print(f"  总销量: {t['汇总']['总销量']} 件")
            print(f"  总利润: {t['汇总']['总利润']:,.0f} 元")
            print(f"  平均毛利率: {t['均值']['平均毛利率']}%")
        
        if '类别汇总' in self.analysis_results:
            c = self.analysis_results['类别汇总']
            print(f"\n【类别排名】")
            print(f"  销售额最高: {c['销售额最高']['类别']} ({c['销售额最高']['值']:,.0f}元)")
            print(f"  销量最高: {c['销量最高']['类别']} ({c['销量最高']['值']}件)")
            print(f"  利润率最高: {c['利润率最高']['类别']} ({c['利润率最高']['值']}%)")
        
        if '相关性解读' in self.analysis_results:
            r = self.analysis_results['相关性解读']
            print(f"\n【相关性分析】")
            print(f"  销售额与销量: {r['销售额与销量']['系数']:.4f} ({r['销售额与销量']['解读']})")
            print(f"  销售额与利润: {r['销售额与利润']['系数']:.4f} ({r['销售额与利润']['解读']})")
        
        print("\n" + "=" * 60)
