import os
import sys
import time
import random

class PlayerPlane:
    """玩家飞机类，使用单例模式"""
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        """单例模式实现"""
        if cls._instance is None:
            cls._instance = super(PlayerPlane, cls).__new__(cls)
        return cls._instance
    
    def __init__(self, width, height):
        """初始化玩家飞机"""
        self.width = width
        self.height = height
        self.x = width // 2
        self.y = height - 10
        self.lives = 3
        self.score = 0
    
    def move_left(self):
        """向左移动"""
        if self.x > 0:
            self.x -= 1
    
    def move_right(self):
        """向右移动"""
        if self.x < self.width - 1:
            self.x += 1
    
    def move_up(self):
        """向上移动"""
        if self.y > 0:
            self.y -= 1
    
    def move_down(self):
        """向下移动"""
        if self.y < self.height - 1:
            self.y += 1

class EnemyPlane:
    """敌机类"""
    def __init__(self, width, height):
        """初始化敌机"""
        self.width = width
        self.height = height
        self.x = random.randint(0, width - 1)
        self.y = 0
        self.speed = random.randint(1, 3)
    
    def move(self):
        """敌机移动"""
        self.y += self.speed
        return self.y < self.height

class Bullet:
    """子弹类"""
    def __init__(self, x, y, direction=1):
        """初始化子弹"""
        self.x = x
        self.y = y
        self.direction = direction  # 1 为向上，-1 为向下
    
    def move(self):
        """子弹移动"""
        self.y -= self.direction
        return 0 <= self.y < 30

class Game:
    """游戏类"""
    def __init__(self, width=40, height=30):
        """初始化游戏"""
        self.width = width
        self.height = height
        self.player = PlayerPlane(width, height)
        self.enemies = []
        self.bullets = []
        self.enemy_bullets = []
        self.game_over = False
        self.score = 0
    
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def draw(self):
        """绘制游戏界面"""
        self.clear_screen()
        
        # 创建游戏网格
        grid = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        
        # 绘制玩家飞机
        grid[self.player.y][self.player.x] = 'A'
        
        # 绘制敌机
        for enemy in self.enemies:
            if 0 <= enemy.y < self.height and 0 <= enemy.x < self.width:
                grid[enemy.y][enemy.x] = 'E'
        
        # 绘制子弹
        for bullet in self.bullets:
            if 0 <= bullet.y < self.height and 0 <= bullet.x < self.width:
                grid[bullet.y][bullet.x] = '|'
        
        # 绘制敌机子弹
        for bullet in self.enemy_bullets:
            if 0 <= bullet.y < self.height and 0 <= bullet.x < self.width:
                grid[bullet.y][bullet.x] = '*'
        
        # 绘制边框
        print('+' + '-' * self.width + '+')
        for row in grid:
            print('|' + ''.join(row) + '|')
        print('+' + '-' * self.width + '+')
        
        # 绘制得分和生命
        print(f"Score: {self.player.score}  Lives: {self.player.lives}")
    
    def update(self):
        """更新游戏状态"""
        # 生成敌机
        if random.random() < 0.1:
            self.enemies.append(EnemyPlane(self.width, self.height))
        
        # 移动敌机
        new_enemies = []
        for enemy in self.enemies:
            if enemy.move():
                new_enemies.append(enemy)
            else:
                # 敌机飞出屏幕，减少玩家生命
                self.player.lives -= 1
        self.enemies = new_enemies
        
        # 移动子弹
        new_bullets = []
        for bullet in self.bullets:
            if bullet.move():
                new_bullets.append(bullet)
        self.bullets = new_bullets
        
        # 移动敌机子弹
        new_enemy_bullets = []
        for bullet in self.enemy_bullets:
            if bullet.move():
                new_enemy_bullets.append(bullet)
        self.enemy_bullets = new_enemy_bullets
        
        # 敌机发射子弹
        for enemy in self.enemies:
            if random.random() < 0.05:
                self.enemy_bullets.append(Bullet(enemy.x, enemy.y, -1))
        
        # 碰撞检测：玩家子弹击中敌机
        new_enemies = []
        new_bullets = []
        for enemy in self.enemies:
            hit = False
            for bullet in self.bullets:
                if enemy.x == bullet.x and enemy.y == bullet.y:
                    hit = True
                    self.player.score += 10
                    break
            if not hit:
                new_enemies.append(enemy)
            else:
                new_bullets = [b for b in self.bullets if not (b.x == enemy.x and b.y == enemy.y)]
        self.enemies = new_enemies
        self.bullets = new_bullets
        
        # 碰撞检测：敌机子弹击中玩家
        for bullet in self.enemy_bullets:
            if bullet.x == self.player.x and bullet.y == self.player.y:
                self.player.lives -= 1
                self.enemy_bullets.remove(bullet)
                break
        
        # 碰撞检测：敌机与玩家碰撞
        for enemy in self.enemies:
            if enemy.x == self.player.x and enemy.y == self.player.y:
                self.player.lives -= 1
                self.enemies.remove(enemy)
                break
        
        # 检查游戏结束
        if self.player.lives <= 0:
            self.game_over = True
    
    def get_input(self):
        """获取用户输入"""
        if os.name == 'nt':
            import msvcrt
            if msvcrt.kbhit():
                key = msvcrt.getch().decode('utf-8').lower()
                if key == 'a':
                    self.player.move_left()
                elif key == 'd':
                    self.player.move_right()
                elif key == 'w':
                    self.player.move_up()
                elif key == 's':
                    self.player.move_down()
                elif key == ' ':
                    self.bullets.append(Bullet(self.player.x, self.player.y - 1))
                elif key == 'q':
                    self.game_over = True
        else:
            # 对于非Windows系统，使用getch
            import sys, tty, termios
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                import select
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    key = sys.stdin.read(1)
                    if key == 'a':
                        self.player.move_left()
                    elif key == 'd':
                        self.player.move_right()
                    elif key == 'w':
                        self.player.move_up()
                    elif key == 's':
                        self.player.move_down()
                    elif key == ' ':
                        self.bullets.append(Bullet(self.player.x, self.player.y - 1))
                    elif key == 'q':
                        self.game_over = True
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    
    def run(self):
        """运行游戏"""
        print("飞机大战游戏开始！")
        print("使用 WASD 或方向键控制飞机，空格键发射子弹，Q 键退出游戏")
        time.sleep(2)
        
        while not self.game_over:
            self.get_input()
            self.update()
            self.draw()
            time.sleep(0.1)
        
        self.clear_screen()
        print("游戏结束！")
        print(f"最终得分：{self.player.score}")

if __name__ == "__main__":
    game = Game()
    game.run()