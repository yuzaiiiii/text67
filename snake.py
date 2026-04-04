#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
经典贪吃蛇游戏
技术栈：纯 Python 实现，无第三方游戏库
架构：蛇身使用单例模式
功能：方向控制、食物生成、移动生长、碰撞检测、计分、游戏结束
跨平台：支持 Windows 和 macOS
"""

import os
import sys
import random
import time

# 跨平台兼容处理
if os.name == 'nt':  # Windows
    import msvcrt
else:  # macOS/Linux
    import termios
    import tty

class Snake:
    """蛇类，使用单例模式确保全局唯一"""
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        """单例模式实现"""
        if cls._instance is None:
            cls._instance = super(Snake, cls).__new__(cls)
        return cls._instance
    
    def __init__(self, width=40, height=20):
        """初始化蛇"""
        if not hasattr(self, 'initialized'):
            self.width = width  # 游戏区域宽度
            self.height = height  # 游戏区域高度
            self.reset()
            self.initialized = True
    
    def reset(self):
        """重置蛇的状态"""
        # 初始位置在屏幕中央
        self.body = [(self.width // 2, self.height // 2),
                    (self.width // 2 - 1, self.height // 2),
                    (self.width // 2 - 2, self.height // 2)]
        self.direction = 'RIGHT'  # 初始方向向右
        self.next_direction = 'RIGHT'  # 下一个方向
        self.score = 0  # 分数
        self.game_over = False  # 游戏结束标志
        self.food = self.generate_food()  # 生成初始食物
    
    def generate_food(self):
        """生成食物"""
        while True:
            food = (random.randint(1, self.width - 2),
                    random.randint(1, self.height - 2))
            # 确保食物不在蛇身上
            if food not in self.body:
                return food
    
    def change_direction(self, direction):
        """改变方向"""
        # 防止直接反向移动
        if (direction == 'UP' and self.direction != 'DOWN') or \
           (direction == 'DOWN' and self.direction != 'UP') or \
           (direction == 'LEFT' and self.direction != 'RIGHT') or \
           (direction == 'RIGHT' and self.direction != 'LEFT'):
            self.next_direction = direction
    
    def move(self):
        """移动蛇"""
        if self.game_over:
            return
        
        # 更新方向
        self.direction = self.next_direction
        
        # 计算新头部位置
        head_x, head_y = self.body[0]
        if self.direction == 'UP':
            new_head = (head_x, head_y - 1)
        elif self.direction == 'DOWN':
            new_head = (head_x, head_y + 1)
        elif self.direction == 'LEFT':
            new_head = (head_x - 1, head_y)
        elif self.direction == 'RIGHT':
            new_head = (head_x + 1, head_y)
        
        # 检查碰撞
        if self.check_collision(new_head):
            self.game_over = True
            return
        
        # 移动蛇身
        self.body.insert(0, new_head)
        
        # 检查是否吃到食物
        if new_head == self.food:
            self.score += 10
            self.food = self.generate_food()
        else:
            self.body.pop()
    
    def check_collision(self, position):
        """检查碰撞"""
        x, y = position
        # 检查边界碰撞
        if x <= 0 or x >= self.width - 1 or y <= 0 or y >= self.height - 1:
            return True
        # 检查自身碰撞
        if position in self.body:
            return True
        return False

class Game:
    """游戏类"""
    def __init__(self, width=40, height=20):
        """初始化游戏"""
        self.width = width
        self.height = height
        self.snake = Snake(width, height)  # 获取蛇实例
        self.speed = 0.15  # 游戏速度
    
    def getch(self):
        """跨平台获取键盘输入"""
        if os.name == 'nt':  # Windows
            if msvcrt.kbhit():
                key = msvcrt.getch().decode('utf-8').upper()
                return key
            return None
        else:  # macOS/Linux
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                key = sys.stdin.read(1).upper()
                return key
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def render(self):
        """渲染游戏界面"""
        self.clear_screen()
        
        # 绘制上边界
        print('+' + '-' * (self.width - 2) + '+')
        
        # 绘制游戏区域
        for y in range(self.height):
            line = '|'
            for x in range(self.width):
                if (x, y) == self.snake.food:
                    line += '*'  # 食物
                elif (x, y) == self.snake.body[0]:
                    line += 'O'  # 蛇头
                elif (x, y) in self.snake.body:
                    line += 'o'  # 蛇身
                elif x == 0 or x == self.width - 1:
                    line += '|'  # 左右边界
                else:
                    line += ' '  # 空白区域
            print(line)
        
        # 绘制下边界
        print('+' + '-' * (self.width - 2) + '+')
        
        # 显示分数
        print(f"分数: {self.snake.score}")
        print("控制: W(上) S(下) A(左) D(右) Q(退出)")
        
        if self.snake.game_over:
            print("游戏结束！按任意键退出...")
    
    def run(self):
        """游戏主循环"""
        while True:
            # 渲染界面
            self.render()
            
            # 检查游戏是否结束
            if self.snake.game_over:
                # 等待用户输入
                self.getch()
                break
            
            # 获取键盘输入
            key = self.getch()
            if key:
                if key == 'W':
                    self.snake.change_direction('UP')
                elif key == 'S':
                    self.snake.change_direction('DOWN')
                elif key == 'A':
                    self.snake.change_direction('LEFT')
                elif key == 'D':
                    self.snake.change_direction('RIGHT')
                elif key == 'Q':
                    break
            
            # 移动蛇
            self.snake.move()
            
            # 控制游戏速度
            time.sleep(self.speed)

if __name__ == "__main__":
    # 创建并运行游戏
    game = Game()
    game.run()
