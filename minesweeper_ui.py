"""
扫雷游戏UI层
使用tkinter实现图形用户界面，与逻辑层交互
"""

import tkinter as tk
from tkinter import messagebox
from minesweeper_logic import MinesweeperLogic


class MinesweeperUI:
    """
    扫雷游戏UI类
    负责创建游戏窗口、按钮、菜单等界面元素，处理用户交互
    """

    def __init__(self, root, rows=10, cols=10, mines=10):
        """
        初始化UI
        :param root: 主窗口
        :param rows: 行数
        :param cols: 列数
        :param mines: 地雷数量
        """
        self.root = root
        self.root.title("扫雷游戏")
        self.root.resizable(False, False)
        
        self.rows = rows
        self.cols = cols
        self.mines = mines
        
        self.logic = MinesweeperLogic(rows, cols, mines)
        self.buttons = []
        self.create_widgets()

    def create_widgets(self):
        """
        创建界面组件
        """
        self.top_frame = tk.Frame(self.root, padx=10, pady=10)
        self.top_frame.pack()
        
        self.mine_label = tk.Label(self.top_frame, text=f"剩余地雷: {self.mines}", font=("Arial", 12))
        self.mine_label.pack(side=tk.LEFT, padx=5)
        
        self.restart_btn = tk.Button(self.top_frame, text="重新开始", command=self.restart_game, font=("Arial", 10))
        self.restart_btn.pack(side=tk.LEFT, padx=5)
        
        self.game_frame = tk.Frame(self.root, padx=10, pady=10)
        self.game_frame.pack()
        
        self.create_buttons()

    def create_buttons(self):
        """
        创建游戏按钮网格
        """
        for i in range(self.rows):
            row_buttons = []
            for j in range(self.cols):
                btn = tk.Button(
                    self.game_frame,
                    text="",
                    width=3,
                    height=1,
                    font=("Arial", 12, "bold"),
                    relief=tk.RAISED
                )
                btn.grid(row=i, column=j, padx=2, pady=2)
                btn.bind("<Button-1>", lambda event, r=i, c=j: self.on_left_click(r, c))
                btn.bind("<Button-3>", lambda event, r=i, c=j: self.on_right_click(r, c))
                row_buttons.append(btn)
            self.buttons.append(row_buttons)

    def on_left_click(self, row, col):
        """
        处理左键点击事件
        :param row: 行号
        :param col: 列号
        """
        result = self.logic.reveal_cell(row, col)
        self.update_board()
        
        if result == 'mine':
            self.show_game_over()
        elif result == 'win':
            self.show_win()

    def on_right_click(self, row, col):
        """
        处理右键点击事件
        :param row: 行号
        :param col: 列号
        """
        self.logic.toggle_flag(row, col)
        self.update_board()

    def update_board(self):
        """
        更新游戏板显示
        """
        flag_count = 0
        
        for row in range(self.rows):
            for col in range(self.cols):
                btn = self.buttons[row][col]
                
                if self.logic.is_revealed(row, col):
                    btn.config(relief=tk.SUNKEN)
                    value = self.logic.get_cell_value(row, col)
                    
                    if value == -1:
                        btn.config(text="💣", bg="#ffcccc")
                    elif value > 0:
                        colors = ["", "#0000ff", "#008000", "#ff0000", "#000080", "#800000", "#008080", "#000000", "#808080"]
                        btn.config(text=str(value), fg=colors[value], bg="#f0f0f0")
                    else:
                        btn.config(text="", bg="#f0f0f0")
                elif self.logic.is_flagged(row, col):
                    btn.config(text="🚩", relief=tk.RAISED)
                    flag_count += 1
                else:
                    btn.config(text="", relief=tk.RAISED, bg="#ffffff")
        
        remaining = self.mines - flag_count
        self.mine_label.config(text=f"剩余地雷: {remaining}")

    def show_game_over(self):
        """
        显示游戏结束
        """
        for row in range(self.rows):
            for col in range(self.cols):
                if self.logic.get_cell_value(row, col) == -1:
                    btn = self.buttons[row][col]
                    btn.config(text="💣", bg="#ffcccc")
        
        messagebox.showerror("游戏结束", "很遗憾，你踩到地雷了！")

    def show_win(self):
        """
        显示胜利
        """
        messagebox.showinfo("恭喜", "太棒了！你成功扫雷！")

    def restart_game(self):
        """
        重新开始游戏
        """
        self.logic.reset_game()
        
        for row in range(self.rows):
            for col in range(self.cols):
                btn = self.buttons[row][col]
                btn.config(text="", relief=tk.RAISED, bg="#ffffff")
        
        self.mine_label.config(text=f"剩余地雷: {self.mines}")
