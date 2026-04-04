import tkinter as tk
from tkinter import messagebox
from minesweeper_logic import MineSweeper

class MineSweeperUI:
    def __init__(self, root):
        """
        初始化扫雷游戏界面
        :param root: 根窗口
        """
        self.root = root
        self.root.title("扫雷游戏")
        self.root.resizable(False, False)
        
        # 游戏配置
        self.size = 10
        self.mine_count = 10
        
        # 创建游戏逻辑实例
        self.game = MineSweeper(self.size, self.mine_count)
        
        # 存储按钮
        self.buttons = []
        
        # 颜色配置
        self.colors = {
            1: "blue",
            2: "green",
            3: "red",
            4: "purple",
            5: "maroon",
            6: "turquoise",
            7: "black",
            8: "gray"
        }
        
        # 创建游戏界面
        self.create_ui()
    
    def create_ui(self):
        """
        创建游戏界面
        """
        # 创建游戏板框架
        self.board_frame = tk.Frame(self.root)
        self.board_frame.pack(pady=10)
        
        # 创建按钮网格
        for i in range(self.size):
            row = []
            for j in range(self.size):
                button = tk.Button(
                    self.board_frame,
                    width=3,
                    height=1,
                    font=('Arial', 12, 'bold'),
                    relief=tk.RAISED
                )
                button.grid(row=i, column=j, padx=1, pady=1)
                # 绑定左键点击事件
                button.bind('<Button-1>', lambda e, x=i, y=j: self.on_left_click(x, y))
                # 绑定右键点击事件
                button.bind('<Button-3>', lambda e, x=i, y=j: self.on_right_click(x, y))
                row.append(button)
            self.buttons.append(row)
        
        # 创建重置按钮
        self.reset_button = tk.Button(
            self.root,
            text="重置游戏",
            command=self.reset_game,
            font=('Arial', 12)
        )
        self.reset_button.pack(pady=10)
    
    def on_left_click(self, x, y):
        """
        左键点击事件处理
        :param x: 格子的x坐标
        :param y: 格子的y坐标
        """
        # 调用游戏逻辑的reveal方法
        result = self.game.reveal(x, y)
        # 更新界面
        self.update_ui()
        
        # 检查游戏是否结束
        if not result:
            # 游戏失败，显示所有地雷
            self.show_all_mines()
            messagebox.showinfo("游戏结束", "你踩到地雷了！游戏失败！")
        elif self.game.game_won:
            # 游戏胜利
            messagebox.showinfo("游戏胜利", "恭喜你，成功扫完所有地雷！")
    
    def on_right_click(self, x, y):
        """
        右键点击事件处理
        :param x: 格子的x坐标
        :param y: 格子的y坐标
        """
        # 调用游戏逻辑的toggle_flag方法
        self.game.toggle_flag(x, y)
        # 更新界面
        self.update_ui()
    
    def update_ui(self):
        """
        更新游戏界面
        """
        for i in range(self.size):
            for j in range(self.size):
                cell_state = self.game.get_cell_state(i, j)
                button = self.buttons[i][j]
                
                if cell_state['revealed']:
                    if cell_state['has_mine']:
                        # 显示地雷
                        button.config(text="💣", bg="red", relief=tk.FLAT)
                    else:
                        # 显示周围地雷数
                        if cell_state['adjacent_mines'] > 0:
                            button.config(
                                text=str(cell_state['adjacent_mines']),
                                fg=self.colors[cell_state['adjacent_mines']],
                                bg="lightgray",
                                relief=tk.FLAT
                            )
                        else:
                            # 周围没有地雷，显示空白
                            button.config(text="", bg="lightgray", relief=tk.FLAT)
                else:
                    if cell_state['flagged']:
                        # 显示标记
                        button.config(text="🚩", bg="yellow")
                    else:
                        # 未翻开的格子
                        button.config(text="", bg="SystemButtonFace", relief=tk.RAISED)
    
    def show_all_mines(self):
        """
        显示所有地雷
        """
        for i in range(self.size):
            for j in range(self.size):
                cell_state = self.game.get_cell_state(i, j)
                if cell_state['has_mine']:
                    button = self.buttons[i][j]
                    button.config(text="💣", bg="red", relief=tk.FLAT)
    
    def reset_game(self):
        """
        重置游戏
        """
        # 重置游戏逻辑
        self.game.reset()
        # 更新界面
        self.update_ui()

def main():
    """
    主函数
    """
    root = tk.Tk()
    app = MineSweeperUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()