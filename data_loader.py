import pandas as pd
from io import StringIO
from config import SAMPLE_DATA

class DataLoader:
    def __init__(self):
        self.data = None
        self.df = None

    def load_from_string(self, data_string=None):
        if data_string is None:
            data_string = SAMPLE_DATA
        print("  [1.1] 从字符串加载数据...")
        self.data = data_string
        self.df = pd.read_csv(StringIO(data_string))
        print(f"  [1.2] 成功加载 {len(self.df)} 行数据，{len(self.df.columns)} 列")
        return self.df

    def load_from_csv(self, file_path):
        print(f"  [1.1] 从文件 {file_path} 加载数据...")
        self.df = pd.read_csv(file_path)
        print(f"  [1.2] 成功加载 {len(self.df)} 行数据，{len(self.df.columns)} 列")
        return self.df

    def get_basic_info(self):
        if self.df is None:
            return "未加载数据"
        
        info = {
            '行数': len(self.df),
            '列数': len(self.df.columns),
            '列名': list(self.df.columns),
            '数据类型': self.df.dtypes.to_dict()
        }
        return info

    def show_sample(self, n=5):
        if self.df is None:
            return "未加载数据"
        return self.df.head(n)

    def get_dataframe(self):
        return self.df
