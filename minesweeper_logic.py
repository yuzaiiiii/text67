import random

class MineSweeper:
    def __init__(self, size=10, mine_count=10):
        """
        初始化扫雷游戏
        :param size: 游戏板大小，默认为10x10
        :param mine_count: 地雷数量，默认为10
        """
        self.size = size
        self.mine_count = mine_count
        self.board = []  # 存储地雷和周围地雷数
        self.revealed = []  # 记录格子是否被翻开
        self.flagged = []  # 记录格子是否被标记
        self.game_over = False  # 游戏是否结束
        self.game_won = False  # 游戏是否胜利
        self.first_click = True  # 是否是第一次点击
        self.initialize_board()
    
    def initialize_board(self):
        """
        初始化游戏板
        """
        # 初始化游戏板，0表示无地雷
        self.board = [[0 for _ in range(self.size)] for _ in range(self.size)]
        # 初始化是否翻开的状态，False表示未翻开
        self.revealed = [[False for _ in range(self.size)] for _ in range(self.size)]
        # 初始化是否标记的状态，False表示未标记
        self.flagged = [[False for _ in range(self.size)] for _ in range(self.size)]
    
    def generate_mines(self, first_x, first_y):
        """
        生成地雷，确保第一次点击的格子及其周围没有地雷
        :param first_x: 第一次点击的x坐标
        :param first_y: 第一次点击的y坐标
        """
        mines_placed = 0
        # 计算第一次点击周围的安全区域
        safe_zone = [(first_x + dx, first_y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) 
                    if 0 <= first_x + dx < self.size and 0 <= first_y + dy < self.size]
        
        while mines_placed < self.mine_count:
            x = random.randint(0, self.size - 1)
            y = random.randint(0, self.size - 1)
            # 确保不在安全区域内放置地雷
            if (x, y) not in safe_zone and self.board[x][y] != -1:
                self.board[x][y] = -1  # -1表示地雷
                mines_placed += 1
        
        # 计算每个格子周围的地雷数
        self.calculate_adjacent_mines()
    
    def calculate_adjacent_mines(self):
        """
        计算每个格子周围的地雷数量
        """
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] != -1:  # 如果不是地雷
                    count = 0
                    # 检查周围8个格子
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            if dx == 0 and dy == 0:
                                continue
                            ni, nj = i + dx, j + dy
                            if 0 <= ni < self.size and 0 <= nj < self.size:
                                if self.board[ni][nj] == -1:
                                    count += 1
                    self.board[i][j] = count
    
    def reveal(self, x, y):
        """
        翻开格子
        :param x: 格子的x坐标
        :param y: 格子的y坐标
        :return: 是否成功翻开（如果是地雷则返回False）
        """
        # 如果游戏已结束，直接返回
        if self.game_over:
            return False
        
        # 如果是第一次点击，生成地雷
        if self.first_click:
            self.generate_mines(x, y)
            self.first_click = False
        
        # 如果格子已经翻开或被标记，直接返回
        if self.revealed[x][y] or self.flagged[x][y]:
            return True
        
        # 标记格子为已翻开
        self.revealed[x][y] = True
        
        # 如果是地雷，游戏结束
        if self.board[x][y] == -1:
            self.game_over = True
            return False
        
        # 如果周围没有地雷，递归翻开周围的格子
        if self.board[x][y] == 0:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    ni, nj = x + dx, y + dy
                    if 0 <= ni < self.size and 0 <= nj < self.size:
                        self.reveal(ni, nj)
        
        # 检查是否获胜
        self.check_win()
        return True
    
    def toggle_flag(self, x, y):
        """
        标记/取消标记格子
        :param x: 格子的x坐标
        :param y: 格子的y坐标
        """
        # 如果游戏已结束，直接返回
        if self.game_over:
            return
        
        # 如果格子已经翻开，不能标记
        if self.revealed[x][y]:
            return
        
        # 切换标记状态
        self.flagged[x][y] = not self.flagged[x][y]
    
    def check_win(self):
        """
        检查是否获胜
        """
        # 计算已翻开的安全格子数量
        revealed_safe = 0
        total_safe = self.size * self.size - self.mine_count
        
        for i in range(self.size):
            for j in range(self.size):
                if self.revealed[i][j] and self.board[i][j] != -1:
                    revealed_safe += 1
        
        # 如果所有安全格子都已翻开，游戏获胜
        if revealed_safe == total_safe:
            self.game_over = True
            self.game_won = True
    
    def get_cell_state(self, x, y):
        """
        获取格子的状态
        :param x: 格子的x坐标
        :param y: 格子的y坐标
        :return: 格子的状态，包括是否翻开、是否有地雷、周围地雷数、是否被标记
        """
        return {
            'revealed': self.revealed[x][y],
            'has_mine': self.board[x][y] == -1,
            'adjacent_mines': self.board[x][y] if self.board[x][y] != -1 else 0,
            'flagged': self.flagged[x][y]
        }
    
    def reset(self):
        """
        重置游戏
        """
        self.game_over = False
        self.game_won = False
        self.first_click = True
        self.initialize_board()