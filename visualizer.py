import matplotlib.pyplot as plt
from config import (
    FONT_CONFIG, FIGURE_CONFIG, CHART_COLORS, COLORS,
    CHART_TITLES, OUTPUT_FILES
)

class Visualizer:
    def __init__(self, df=None):
        self.df = df
        self.saved_charts = []
        self._setup_fonts()

    def _setup_fonts(self):
        for key, value in FONT_CONFIG.items():
            plt.rcParams[key] = value

    def set_dataframe(self, df):
        self.df = df
        return self

    def _save_and_close(self, filename, fig=None, show_title=True):
        if fig is None:
            fig = plt.gcf()
        
        plt.tight_layout()
        fig.savefig(filename, dpi=FIGURE_CONFIG['dpi'], 
                    bbox_inches=FIGURE_CONFIG['bbox_inches'],
                    facecolor=FIGURE_CONFIG['facecolor'])
        plt.close(fig)
        self.saved_charts.append(filename)
        print(f"  [图表] 已保存: {filename}")

    def plot_category_sales_bar(self, group_col='产品类别', sales_col='销售额'):
        if self.df is None:
            return None
        
        print("  [4.1] 创建类别销售额柱状图...")
        
        category_sales = self.df.groupby(group_col)[sales_col].sum().sort_values(ascending=False)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        bars = ax.bar(
            category_sales.index, 
            category_sales.values, 
            color=CHART_COLORS[:len(category_sales)],
            edgecolor='black',
            alpha=0.85,
            linewidth=1.5
        )
        
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.,
                height * 1.01,
                f'{height:,.0f}',
                ha='center',
                va='bottom',
                fontsize=11,
                fontweight='bold',
                color='#333333'
            )
        
        ax.set_title(
            CHART_TITLES['category_sales'],
            fontsize=14,
            fontweight='bold',
            pad=20
        )
        ax.set_xlabel('产品类别', fontsize=12, labelpad=12)
        ax.set_ylabel('销售额 (元)', fontsize=12, labelpad=12)
        ax.tick_params(axis='both', labelsize=10)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        self._save_and_close(OUTPUT_FILES['category_sales'], fig)
        return fig

    def plot_sales_profit_trend(self, date_col='日期', sales_col='销售额', profit_col='利润'):
        if self.df is None:
            return None
        
        print("  [4.2] 创建销售额与利润趋势图...")
        
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        line1 = ax1.plot(
            self.df[date_col],
            self.df[sales_col],
            marker='o',
            linewidth=3,
            color=COLORS['blue'],
            markerfacecolor='white',
            markeredgewidth=2.5,
            markersize=10,
            label='销售额'
        )
        ax1.fill_between(
            self.df[date_col],
            self.df[sales_col],
            alpha=0.15,
            color=COLORS['blue']
        )
        
        ax2 = ax1.twinx()
        line2 = ax2.plot(
            self.df[date_col],
            self.df[profit_col],
            marker='s',
            linewidth=3,
            color=COLORS['red'],
            markerfacecolor='white',
            markeredgewidth=2.5,
            markersize=8,
            label='利润',
            linestyle='--'
        )
        ax2.fill_between(
            self.df[date_col],
            self.df[profit_col],
            alpha=0.15,
            color=COLORS['red']
        )
        
        ax1.set_title(
            CHART_TITLES['trend'],
            fontsize=14,
            fontweight='bold',
            pad=20
        )
        ax1.set_xlabel('日期', fontsize=12, labelpad=12)
        ax1.set_ylabel('销售额 (元)', fontsize=12, labelpad=12, color=COLORS['blue'])
        ax2.set_ylabel('利润 (元)', fontsize=12, labelpad=12, color=COLORS['red'])
        
        ax1.tick_params(axis='y', labelsize=10, labelcolor=COLORS['blue'])
        ax2.tick_params(axis='y', labelsize=10, labelcolor=COLORS['red'])
        ax1.tick_params(axis='x', labelsize=10, rotation=45)
        
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(
            lines,
            labels,
            loc='upper left',
            fontsize=10,
            framealpha=0.9,
            fancybox=True,
            shadow=True
        )
        
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.set_axisbelow(True)
        
        ax1.spines['top'].set_visible(False)
        ax2.spines['top'].set_visible(False)
        
        self._save_and_close(OUTPUT_FILES['trend'], fig)
        return fig

    def plot_volume_pie_chart(self, group_col='产品类别', volume_col='销量'):
        if self.df is None:
            return None
        
        print("  [4.3] 创建销量占比饼图...")
        
        category_volume = self.df.groupby(group_col)[volume_col].sum()
        explode = [
            0.08 if x == category_volume.idxmax() else 0 
            for x in category_volume.index
        ]
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        wedges, texts, autotexts = ax.pie(
            category_volume.values,
            labels=category_volume.index,
            autopct='%1.1f%%',
            startangle=90,
            colors=CHART_COLORS[:len(category_volume)],
            explode=explode,
            textprops={
                'fontsize': 11,
                'fontweight': 'medium'
            },
            wedgeprops={
                'edgecolor': 'white',
                'linewidth': 2.5,
                'alpha': 0.9
            },
            pctdistance=0.85,
            labeldistance=1.1
        )
        
        for autotext in autotexts:
            autotext.set_fontsize(12)
            autotext.set_fontweight('bold')
            autotext.set_color('white')
        
        ax.set_title(
            CHART_TITLES['volume_pie'],
            fontsize=14,
            fontweight='bold',
            pad=30
        )
        ax.axis('equal')
        
        total_volume = category_volume.sum()
        ax.text(
            0,
            -1.3,
            f'总销量: {total_volume} 件',
            ha='center',
            fontsize=11,
            fontweight='bold',
            color='#333333'
        )
        
        self._save_and_close(OUTPUT_FILES['volume_pie'], fig)
        return fig

    def plot_correlation_scatter(self, x_col='销量', y_col='销售额', color_col='利润', 
                                   label_col='产品类别'):
        if self.df is None:
            return None
        
        print("  [4.4] 创建相关性分析散点图...")
        
        fig, ax = plt.subplots(figsize=(10, 7))
        
        scatter = ax.scatter(
            self.df[x_col],
            self.df[y_col],
            c=self.df[color_col],
            cmap='RdYlGn',
            s=200,
            alpha=0.8,
            edgecolor='black',
            linewidth=1.5,
            marker='o'
        )
        
        for i, txt in enumerate(self.df[label_col]):
            ax.annotate(
                txt,
                (self.df[x_col].iloc[i], self.df[y_col].iloc[i]),
                fontsize=9,
                ha='left',
                va='bottom',
                xytext=(5, 5),
                textcoords='offset points',
                fontweight='medium',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7, edgecolor='none')
            )
        
        cbar = plt.colorbar(scatter, ax=ax)
        cbar.set_label('利润 (元)', fontsize=11, labelpad=12)
        cbar.ax.tick_params(labelsize=10)
        
        ax.set_title(
            CHART_TITLES['correlation'],
            fontsize=14,
            fontweight='bold',
            pad=20
        )
        ax.set_xlabel(f'{x_col} (件)', fontsize=12, labelpad=12)
        ax.set_ylabel(f'{y_col} (元)', fontsize=12, labelpad=12)
        ax.tick_params(axis='both', labelsize=10)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        corr = self.df[[x_col, y_col]].corr().iloc[0, 1].round(4)
        ax.text(
            0.02,
            0.98,
            f'相关系数: {corr}',
            transform=ax.transAxes,
            fontsize=11,
            fontweight='bold',
            verticalalignment='top',
            bbox=dict(boxstyle='round,pad=0.4', facecolor=COLORS['blue'], alpha=0.8, edgecolor='none')
        )
        
        self._save_and_close(OUTPUT_FILES['correlation'], fig)
        return fig

    def generate_all_charts(self):
        if self.df is None:
            print("错误: 未设置数据框")
            return []
        
        print("\n【第4步】可视化展示")
        print("-" * 60)
        
        self.plot_category_sales_bar()
        self.plot_sales_profit_trend()
        self.plot_volume_pie_chart()
        self.plot_correlation_scatter()
        
        return self.saved_charts

    def get_saved_charts(self):
        return self.saved_charts
