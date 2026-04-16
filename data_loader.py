import pandas as pd


def load_data(file_path):
    """
    从CSV文件加载数据
    :param file_path: CSV文件路径
    :return: 加载的DataFrame
    """
    df = pd.read_csv(file_path)
    print(f"数据加载成功，共 {len(df)} 条记录，{len(df.columns)} 个字段")
    return df


def clean_data(df):
    """
    数据清洗
    :param df: 原始DataFrame
    :return: 清洗后的DataFrame
    """
    print("\n开始数据清洗...")
    
    # 检查缺失值
    missing_values = df.isnull().sum()
    if missing_values.sum() > 0:
        print(f"发现缺失值:\n{missing_values}")
        df = df.dropna()
        print(f"删除缺失值后剩余 {len(df)} 条记录")
    else:
        print("未发现缺失值")
    
    # 检查重复值
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        print(f"发现 {duplicate_count} 条重复记录")
        df = df.drop_duplicates()
        print(f"删除重复值后剩余 {len(df)} 条记录")
    else:
        print("未发现重复值")
    
    # 数据类型转换
    df['日期'] = pd.to_datetime(df['日期'])
    
    # 添加计算字段
    df['利润'] = df['销售额'] - df['成本']
    df['利润率'] = df['利润'] / df['销售额'] * 100
    df['单价'] = df['销售额'] / df['销量']
    
    print("数据清洗完成")
    return df


def prepare_data(file_path):
    """
    数据准备全流程
    :param file_path: CSV文件路径
    :return: 处理后的DataFrame
    """
    df = load_data(file_path)
    df = clean_data(df)
    return df