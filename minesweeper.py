import tkinter as tk
import random
from tkinter import messagebox

class Minesweeper:
    def __init__(self, root, rows=10, cols=10, mines=15):
        self.root = root
        self.root.title("扫雷游戏 (10x10)")
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.flags = 0
        self.revealed = 0
        self.game_over = False
        self.game_won = False
        self.first_click = True
        
        self.board = [[0 for _ in range(cols)] for _ in range(rows)]
        self.revealed_board = [[False for _ in range(cols)] for _ in range(rows)]
        self.flagged_board = [[False for _ in range(cols)] for _ in range(rows)]
        
        self.buttons = [[None for _ in range(cols)] for _ in range(rows)]
        self.colors = ['', 'blue', 'green', 'red', 'darkblue', 'darkred', 'cyan', 'black', 'gray']
        
        self._create_gui()
    
    def _place_mines(self, exclude_row, exclude_col):
        excluded = set()
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                new_row, new_col = exclude_row + dr, exclude_col + dc
                if 0 <= new_row < self.rows and 0 <= new_col < self.cols:
                    excluded.add((new_row, new_col))
        
        mines_placed = 0
        while mines_placed < self.mines:
            row = random.randint(0, self.rows - 1)
            col = random.randint(0, self.cols - 1)
            if self.board[row][col] != -1 and (row, col) not in excluded:
                self.board[row][col] = -1
                mines_placed += 1
        
        self._calculate_adjacent_mines()
    
    def _calculate_adjacent_mines(self):
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] == -1:
                    continue
                count = 0
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        new_row, new_col = row + dr, col + dc
                        if 0 <= new_row < self.rows and 0 <= new_col < self.cols:
                            if self.board[new_row][new_col] == -1:
                                count += 1
                self.board[row][col] = count
    
    def _create_gui(self):
        frame = tk.Frame(self.root)
        frame.pack(padx=10, pady=10)
        
        self.info_label = tk.Label(frame, text=f"剩余地雷: {self.mines - self.flags}", font=('Arial', 12))
        self.info_label.grid(row=0, column=0, columnspan=self.cols, pady=5)
        
        for row in range(self.rows):
            for col in range(self.cols):
                button = tk.Button(
                    frame,
                    width=2,
                    height=1,
                    font=('Arial', 12, 'bold'),
                    relief=tk.RAISED
                )
                button.grid(row=row+1, column=col, padx=1, pady=1)
                button.bind('<Button-1>', lambda e, r=row, c=col: self._on_left_click(r, c))
                button.bind('<Button-3>', lambda e, r=row, c=col: self._on_right_click(r, c))
                self.buttons[row][col] = button
        
        restart_btn = tk.Button(frame, text="重新开始", command=self._restart_game, font=('Arial', 10))
        restart_btn.grid(row=self.rows+1, column=0, columnspan=self.cols, pady=10)
        
        tip_label = tk.Label(frame, text="左键: 翻开 | 右键: 标记/取消标记", font=('Arial', 9), fg='gray')
        tip_label.grid(row=self.rows+2, column=0, columnspan=self.cols, pady=2)
    
    def _update_remaining_mines(self):
        remaining = max(0, self.mines - self.flags)
        self.info_label.config(text=f"剩余地雷: {remaining}")
    
    def _on_left_click(self, row, col):
        if self.game_over or self.game_won:
            return
        if self.revealed_board[row][col] or self.flagged_board[row][col]:
            return
        
        if self.first_click:
            self.first_click = False
            self._place_mines(row, col)
        
        self._reveal_cell(row, col)
    
    def _on_right_click(self, row, col):
        if self.game_over or self.game_won:
            return
        if self.revealed_board[row][col]:
            return
        
        if self.flagged_board[row][col]:
            self.flagged_board[row][col] = False
            self.flags -= 1
            self.buttons[row][col].config(text='', bg='SystemButtonFace')
        else:
            self.flagged_board[row][col] = True
            self.flags += 1
            self.buttons[row][col].config(text='▲', bg='yellow')
        
        self._update_remaining_mines()
    
    def _reveal_cell(self, row, col):
        if self.revealed_board[row][col]:
            return
        
        self.revealed_board[row][col] = True
        self.revealed += 1
        
        if self.board[row][col] == -1:
            self._game_over(False)
            return
        
        value = self.board[row][col]
        if value == 0:
            self.buttons[row][col].config(
                text='',
                bg='lightgray',
                relief=tk.SUNKEN,
                state=tk.DISABLED
            )
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    new_row, new_col = row + dr, col + dc
                    if 0 <= new_row < self.rows and 0 <= new_col < self.cols:
                        if not self.revealed_board[new_row][new_col] and not self.flagged_board[new_row][new_col]:
                            self._reveal_cell(new_row, new_col)
        else:
            self.buttons[row][col].config(
                text=str(value),
                fg=self.colors[value],
                bg='lightgray',
                relief=tk.SUNKEN,
                state=tk.DISABLED
            )
        
        if self.revealed == self.rows * self.cols - self.mines:
            self._game_over(True)
    
    def _game_over(self, won):
        self.game_over = True
        self.game_won = won
        
        if won:
            self.info_label.config(text="恭喜你！游戏胜利！", fg='green')
            for row in range(self.rows):
                for col in range(self.cols):
                    if self.board[row][col] == -1 and not self.flagged_board[row][col]:
                        self.buttons[row][col].config(
                            text='▲',
                            bg='lightgreen',
                            fg='green'
                        )
            messagebox.showinfo("胜利", "恭喜你扫雷成功！")
        else:
            self.info_label.config(text="游戏失败！踩到地雷了！", fg='red')
            for row in range(self.rows):
                for col in range(self.cols):
                    if self.board[row][col] == -1:
                        if not self.flagged_board[row][col]:
                            self.buttons[row][col].config(
                                text='*',
                                bg='red',
                                fg='white'
                            )
                    elif self.flagged_board[row][col]:
                        self.buttons[row][col].config(
                            text='▲',
                            bg='orange',
                            fg='red'
                        )
            messagebox.showerror("失败", "很遗憾，你踩到地雷了！")
    
    def _restart_game(self):
        self.game_over = False
        self.game_won = False
        self.first_click = True
        self.flags = 0
        self.revealed = 0
        
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.revealed_board = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.flagged_board = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        
        for row in range(self.rows):
            for col in range(self.cols):
                self.buttons[row][col].config(
                    text='',
                    bg='SystemButtonFace',
                    fg='black',
                    relief=tk.RAISED,
                    state=tk.NORMAL
                )
        
        self._update_remaining_mines()
        self.info_label.config(fg='black')

def main():
    root = tk.Tk()
    root.resizable(False, False)
    game = Minesweeper(root)
    root.mainloop()

if __name__ == "__main__":
    main()
