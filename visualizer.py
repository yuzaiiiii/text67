import matplotlib.pyplot as plt
from config import CHART_CONFIG, CHART_COLORS, COLORS, FONT_CONFIG

class ChartVisualizer:
    def __init__(self, df=None):
        self.df = df
        self.saved_charts = []
        self._setup_style()

    def _setup_style(self):
        for key, value in FONT_CONFIG.items():
            plt.rcParams[key] = value

    def set_dataframe(self, df):
        self.df = df
        return self

    def _save_chart(self, filename, fig=None):
        if fig is None:
            fig = plt.gcf()
        plt.tight_layout()
        fig.savefig(
            filename,
            dpi=CHART_CONFIG['dpi'],
            bbox_inches=CHART_CONFIG['bbox_inches'],
            facecolor=CHART_CONFIG['facecolor']
        )
        plt.close(fig)
        self.saved_charts.append(filename)
        print(f"  [图表] 已保存: {filename}")

    def _apply_style(self, ax, title, xlabel=None, ylabel=None):
        ax.set_title(title, fontsize=CHART_CONFIG['title_fontsize'], fontweight='bold', pad=20)
        if xlabel:
            ax.set_xlabel(xlabel, fontsize=CHART_CONFIG['label_fontsize'], labelpad=12)
        if ylabel:
            ax.set_ylabel(ylabel, fontsize=CHART_CONFIG['label_fontsize'], labelpad=12)
        ax.tick_params(axis='both', labelsize=CHART_CONFIG['tick_fontsize'])
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    def plot_bar_chart(self, group_col='产品类别', value_col='销售额', title='', filename=''):
        if self.df is None:
            return None
        
        print("  [4.1] 创建柱状图...")
        
        data = self.df.groupby(group_col)[value_col].sum().sort_values(ascending=False)
        
        fig, ax = plt.subplots(figsize=CHART_CONFIG['figsize'])
        
        bars = ax.bar(data.index, data.values, color=CHART_COLORS[:len(data)],
                      edgecolor='black', alpha=0.85, linewidth=1.5)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height * 1.01,
                    f'{height:,.0f}', ha='center', va='bottom',
                    fontsize=11, fontweight='bold', color='#333333')
        
        self._apply_style(ax, title, xlabel='产品类别', ylabel='销售额 (元)')
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        self._save_chart(filename, fig)
        return fig

    def plot_line_chart(self, date_col='日期', sales_col='销售额', profit_col='利润', title='', filename=''):
        if self.df is None:
            return None
        
        print("  [4.2] 创建折线图...")
        
        fig, ax1 = plt.subplots(figsize=CHART_CONFIG['figsize'])
        
        line1 = ax1.plot(self.df[date_col], self.df[sales_col], marker='o',
                         linewidth=3, color=COLORS['blue'],
                         markerfacecolor='white', markeredgewidth=2.5, markersize=10,
                         label='销售额')
        ax1.fill_between(self.df[date_col], self.df[sales_col], alpha=0.15, color=COLORS['blue'])
        
        ax2 = ax1.twinx()
        line2 = ax2.plot(self.df[date_col], self.df[profit_col], marker='s',
                         linewidth=3, color=COLORS['red'],
                         markerfacecolor='white', markeredgewidth=2.5, markersize=8,
                         label='利润', linestyle='--')
        ax2.fill_between(self.df[date_col], self.df[profit_col], alpha=0.15, color=COLORS['red'])
        
        ax1.set_title(title, fontsize=CHART_CONFIG['title_fontsize'], fontweight='bold', pad=20)
        ax1.set_xlabel('日期', fontsize=CHART_CONFIG['label_fontsize'], labelpad=12)
        ax1.set_ylabel('销售额 (元)', fontsize=CHART_CONFIG['label_fontsize'], labelpad=12, color=COLORS['blue'])
        ax2.set_ylabel('利润 (元)', fontsize=CHART_CONFIG['label_fontsize'], labelpad=12, color=COLORS['red'])
        
        ax1.tick_params(axis='y', labelsize=CHART_CONFIG['tick_fontsize'], labelcolor=COLORS['blue'])
        ax2.tick_params(axis='y', labelsize=CHART_CONFIG['tick_fontsize'], labelcolor=COLORS['red'])
        ax1.tick_params(axis='x', labelsize=CHART_CONFIG['tick_fontsize'], rotation=45)
        
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left', fontsize=10, framealpha=0.9)
        
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.set_axisbelow(True)
        ax1.spines['top'].set_visible(False)
        ax2.spines['top'].set_visible(False)
        
        self._save_chart(filename, fig)
        return fig

    def plot_pie_chart(self, group_col='产品类别', value_col='销量', title='', filename=''):
        if self.df is None:
            return None
        
        print("  [4.3] 创建饼图...")
        
        data = self.df.groupby(group_col)[value_col].sum()
        explode = [0.08 if x == data.idxmax() else 0 for x in data.index]
        
        fig, ax = plt.subplots(figsize=CHART_CONFIG['figsize'])
        
        wedges, texts, autotexts = ax.pie(
            data.values, labels=data.index, autopct='%1.1f%%',
            startangle=90, colors=CHART_COLORS[:len(data)], explode=explode,
            textprops={'fontsize': 11, 'fontweight': 'medium'},
            wedgeprops={'edgecolor': 'white', 'linewidth': 2.5, 'alpha': 0.9},
            pctdistance=0.85, labeldistance=1.1
        )
        
        for autotext in autotexts:
            autotext.set_fontsize(12)
            autotext.set_fontweight('bold')
            autotext.set_color('white')
        
        ax.set_title(title, fontsize=CHART_CONFIG['title_fontsize'], fontweight='bold', pad=30)
        ax.axis('equal')
        
        total = data.sum()
        ax.text(0, -1.3, f'总销量: {total} 件', ha='center',
                fontsize=11, fontweight='bold', color='#333333')
        
        self._save_chart(filename, fig)
        return fig

    def plot_scatter_chart(self, x_col='销量', y_col='销售额', color_col='利润', 
                           label_col='产品类别', title='', filename=''):
        if self.df is None:
            return None
        
        print("  [4.4] 创建散点图...")
        
        fig, ax = plt.subplots(figsize=CHART_CONFIG['figsize'])
        
        scatter = ax.scatter(
            self.df[x_col], self.df[y_col], c=self.df[color_col],
            cmap='RdYlGn', s=200, alpha=0.8, edgecolor='black', linewidth=1.5
        )
        
        for i, txt in enumerate(self.df[label_col]):
            ax.annotate(
                txt, (self.df[x_col].iloc[i], self.df[y_col].iloc[i]),
                fontsize=9, ha='left', va='bottom', xytext=(5, 5),
                textcoords='offset points', fontweight='medium',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7, edgecolor='none')
            )
        
        cbar = plt.colorbar(scatter, ax=ax)
        cbar.set_label('利润 (元)', fontsize=CHART_CONFIG['label_fontsize'], labelpad=12)
        cbar.ax.tick_params(labelsize=CHART_CONFIG['tick_fontsize'])
        
        self._apply_style(ax, title, xlabel=f'{x_col} (件)', ylabel=f'{y_col} (元)')
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        corr = self.df[[x_col, y_col]].corr().iloc[0, 1].round(4)
        ax.text(0.02, 0.98, f'相关系数: {corr}', transform=ax.transAxes,
                fontsize=11, fontweight='bold', verticalalignment='top',
                bbox=dict(boxstyle='round,pad=0.4', facecolor=COLORS['blue'], alpha=0.8, edgecolor='none'))
        
        self._save_chart(filename, fig)
        return fig

    def generate_all_charts(self, charts_info):
        if self.df is None:
            print("错误: 未设置数据框")
            return []
        
        print("\n【第4步】可视化展示")
        print("-" * 60)
        
        for chart in charts_info:
            if chart['type'] == 'bar':
                self.plot_bar_chart(title=chart['title'], filename=chart['filename'])
            elif chart['type'] == 'line':
                self.plot_line_chart(title=chart['title'], filename=chart['filename'])
            elif chart['type'] == 'pie':
                self.plot_pie_chart(title=chart['title'], filename=chart['filename'])
            elif chart['type'] == 'scatter':
                self.plot_scatter_chart(title=chart['title'], filename=chart['filename'])
        
        return self.saved_charts

    def get_saved_charts(self):
        return self.saved_charts
