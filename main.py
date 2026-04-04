"""
扫雷游戏主程序
整合逻辑层和UI层，启动游戏
"""

import tkinter as tk
from minesweeper_ui import MinesweeperUI


def main():
    """
    主函数，启动游戏
    """
    root = tk.Tk()
    app = MinesweeperUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
