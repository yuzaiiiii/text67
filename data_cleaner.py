import pandas as pd

class DataCleaner:
    def __init__(self, df=None):
        self.df = df
        self.cleaning_report = {}

    def set_dataframe(self, df):
        self.df = df
        return self

    def convert_dates(self, date_column='日期'):
        if self.df is None:
            return self
        
        print(f"  [2.1] 转换日期列 '{date_column}'...")
        original_dtype = self.df[date_column].dtype
        self.df[date_column] = pd.to_datetime(self.df[date_column])
        new_dtype = self.df[date_column].dtype
        
        self.cleaning_report['日期转换'] = {
            '原类型': str(original_dtype),
            '新类型': str(new_dtype),
            '成功': True
        }
        print(f"  [2.2] 日期列已从 {original_dtype} 转换为 {new_dtype}")
        return self

    def calculate_profit(self, sales_col='销售额', cost_col='成本', profit_col='利润'):
        if self.df is None:
            return self
        
        print(f"  [2.3] 计算利润字段 '{profit_col}'...")
        self.df[profit_col] = self.df[sales_col] - self.df[cost_col]
        
        total_profit = self.df[profit_col].sum()
        avg_profit = self.df[profit_col].mean()
        
        self.cleaning_report['利润计算'] = {
            '总利润': total_profit,
            '平均利润': round(avg_profit, 2),
            '成功': True
        }
        print(f"  [2.4] 利润计算完成，总利润: {total_profit:,.0f}，平均利润: {avg_profit:,.0f}")
        return self

    def check_missing_values(self):
        if self.df is None:
            return self
        
        print("  [2.5] 检查缺失值...")
        missing = self.df.isnull().sum()
        total_missing = missing.sum()
        
        self.cleaning_report['缺失值'] = {
            '各列缺失数': missing.to_dict(),
            '总缺失数': int(total_missing),
            '状态': '无缺失值' if total_missing == 0 else f'存在 {total_missing} 个缺失值'
        }
        
        if total_missing == 0:
            print("  [2.6] 数据质量良好，无缺失值")
        else:
            print(f"  [2.6] 警告：发现 {total_missing} 个缺失值")
            print(f"        各列缺失情况: {missing.to_dict()}")
        
        return self

    def check_duplicates(self):
        if self.df is None:
            return self
        
        print("  [2.7] 检查重复行...")
        duplicate_count = self.df.duplicated().sum()
        
        self.cleaning_report['重复值'] = {
            '重复行数': int(duplicate_count),
            '状态': '无重复行' if duplicate_count == 0 else f'存在 {duplicate_count} 行重复数据'
        }
        
        if duplicate_count == 0:
            print("  [2.8] 数据质量良好，无重复行")
        else:
            print(f"  [2.8] 警告：发现 {duplicate_count} 行重复数据")
        
        return self

    def validate_numeric_columns(self, columns=None):
        if self.df is None:
            return self
        
        if columns is None:
            columns = ['销售额', '销量', '成本', '利润']
        
        print("  [2.9] 验证数值列...")
        validation_report = {}
        
        for col in columns:
            if col in self.df.columns:
                col_dtype = self.df[col].dtype
                is_numeric = pd.api.types.is_numeric_dtype(col_dtype)
                validation_report[col] = {
                    '类型': str(col_dtype),
                    '是数值型': is_numeric,
                    '最小值': float(self.df[col].min()) if is_numeric else None,
                    '最大值': float(self.df[col].max()) if is_numeric else None
                }
        
        self.cleaning_report['数值验证'] = validation_report
        print("  [2.10] 数值列验证完成")
        
        return self

    def get_cleaning_report(self):
        return self.cleaning_report

    def get_dataframe(self):
        return self.df

    def get_data_types(self):
        if self.df is None:
            return {}
        return self.df.dtypes.to_dict()
