"""
扫雷游戏逻辑层
实现游戏的核心逻辑，包括地雷生成、格子状态管理、胜负判定等
"""


class MinesweeperLogic:
    """
    扫雷游戏逻辑类
    负责管理游戏状态、生成地雷、计算周围雷数等核心功能
    """

    def __init__(self, rows=10, cols=10, mines=10):
        """
        初始化游戏
        :param rows: 行数，默认10
        :param cols: 列数，默认10
        :param mines: 地雷数量，默认10
        """
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.board = []
        self.revealed = []
        self.flagged = []
        self.game_over = False
        self.game_won = False
        self.first_click = True

    def init_board(self, exclude_row=None, exclude_col=None):
        """
        初始化游戏板，生成地雷
        :param exclude_row: 排除的行（第一次点击的位置）
        :param exclude_col: 排除的列（第一次点击的位置）
        """
        import random
        
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.revealed = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.flagged = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        
        mines_placed = 0
        while mines_placed < self.mines:
            row = random.randint(0, self.rows - 1)
            col = random.randint(0, self.cols - 1)
            
            if (row == exclude_row and col == exclude_col):
                continue
            if self.board[row][col] == -1:
                continue
            
            self.board[row][col] = -1
            mines_placed += 1
        
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] == -1:
                    continue
                self.board[row][col] = self.count_adjacent_mines(row, col)

    def count_adjacent_mines(self, row, col):
        """
        计算指定格子周围的地雷数量
        :param row: 行号
        :param col: 列号
        :return: 周围地雷数量
        """
        count = 0
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if self.board[nr][nc] == -1:
                        count += 1
        return count

    def reveal_cell(self, row, col):
        """
        揭示格子
        :param row: 行号
        :param col: 列号
        :return: 游戏结果（'mine', 'win', 'continue'）
        """
        if self.game_over or self.game_won:
            return 'continue'
        
        if self.flagged[row][col]:
            return 'continue'
        
        if self.revealed[row][col]:
            return 'continue'
        
        if self.first_click:
            self.first_click = False
            self.init_board(row, col)
        
        self.revealed[row][col] = True
        
        if self.board[row][col] == -1:
            self.game_over = True
            return 'mine'
        
        if self.board[row][col] == 0:
            self.reveal_empty_cells(row, col)
        
        if self.check_win():
            self.game_won = True
            return 'win'
        
        return 'continue'

    def reveal_empty_cells(self, row, col):
        """
        递归揭示空白格子及其周围格子
        :param row: 行号
        :param col: 列号
        """
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if not self.revealed[nr][nc] and not self.flagged[nr][nc]:
                        self.revealed[nr][nc] = True
                        if self.board[nr][nc] == 0:
                            self.reveal_empty_cells(nr, nc)

    def toggle_flag(self, row, col):
        """
        切换格子的标记状态
        :param row: 行号
        :param col: 列号
        """
        if self.game_over or self.game_won:
            return
        
        if self.revealed[row][col]:
            return
        
        self.flagged[row][col] = not self.flagged[row][col]

    def check_win(self):
        """
        检查游戏是否胜利
        :return: 是否胜利
        """
        for row in range(self.rows):
            for col in range(self.cols):
                if not self.revealed[row][col] and self.board[row][col] != -1:
                    return False
        return True

    def reset_game(self):
        """
        重置游戏
        """
        self.first_click = True
        self.game_over = False
        self.game_won = False
        self.board = []
        self.revealed = []
        self.flagged = []

    def get_cell_value(self, row, col):
        """
        获取格子的值
        :param row: 行号
        :param col: 列号
        :return: 格子值
        """
        return self.board[row][col]

    def is_revealed(self, row, col):
        """
        检查格子是否已揭示
        :param row: 行号
        :param col: 列号
        :return: 是否已揭示
        """
        return self.revealed[row][col]

    def is_flagged(self, row, col):
        """
        检查格子是否已标记
        :param row: 行号
        :param col: 列号
        :return: 是否已标记
        """
        return self.flagged[row][col]
