import tkinter as tk
import random
import time


class PlayerPlane:
    """玩家飞机类，使用单例模式确保全局唯一"""
    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        """单例模式实现方法"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, canvas, width, height):
        """初始化玩家飞机"""
        if PlayerPlane._initialized:
            return
        PlayerPlane._initialized = True
        self.canvas = canvas
        self.width = width
        self.height = height
        self.x = width // 2
        self.y = height - 80
        self.speed = 5
        self.bullets = []
        self.last_shot_time = 0
        self.shoot_interval = 200
        self.lives = 3
        self.invincible = False
        self.invincible_time = 0

    def draw(self):
        """绘制玩家飞机"""
        color = "white" if not self.invincible or int(time.time() * 10) % 2 == 0 else "gray"
        self.canvas.create_polygon(
            self.x, self.y - 25,
            self.x - 20, self.y + 20,
            self.x + 20, self.y + 20,
            fill=color, outline="blue", width=2
        )
        self.canvas.create_oval(
            self.x - 10, self.y + 20,
            self.x + 10, self.y + 30,
            fill="orange", outline="red"
        )

    def move_left(self):
        """向左移动"""
        self.x = max(25, self.x - self.speed)

    def move_right(self):
        """向右移动"""
        self.x = min(self.width - 25, self.x + self.speed)

    def move_up(self):
        """向上移动"""
        self.y = max(25, self.y - self.speed)

    def move_down(self):
        """向下移动"""
        self.y = min(self.height - 25, self.y + self.speed)

    def shoot(self):
        """发射子弹"""
        current_time = int(time.time() * 1000)
        if current_time - self.last_shot_time >= self.shoot_interval:
            self.last_shot_time = current_time
            bullet = Bullet(self.canvas, self.x, self.y - 25, -8, "yellow")
            self.bullets.append(bullet)

    def update(self):
        """更新子弹和无敌状态"""
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.y < 0:
                self.bullets.remove(bullet)
        if self.invincible and int(time.time() * 1000) - self.invincible_time > 2000:
            self.invincible = False


class EnemyPlane:
    """敌机类"""
    def __init__(self, canvas, width):
        """初始化敌机"""
        self.canvas = canvas
        self.width = width
        self.x = random.randint(30, width - 30)
        self.y = -30
        self.speed = random.randint(2, 4)
        self.health = 1

    def draw(self):
        """绘制敌机"""
        self.canvas.create_polygon(
            self.x, self.y + 25,
            self.x - 20, self.y - 20,
            self.x + 20, self.y - 20,
            fill="red", outline="darkred", width=2
        )

    def update(self):
        """更新敌机位置"""
        self.y += self.speed

    def is_off_screen(self, height):
        """判断敌机是否超出屏幕"""
        return self.y > height + 30


class Bullet:
    """子弹类"""
    def __init__(self, canvas, x, y, speed, color):
        """初始化子弹"""
        self.canvas = canvas
        self.x = x
        self.y = y
        self.speed = speed
        self.color = color

    def draw(self):
        """绘制子弹"""
        self.canvas.create_oval(
            self.x - 3, self.y - 8,
            self.x + 3, self.y + 8,
            fill=self.color, outline=self.color
        )

    def update(self):
        """更新子弹位置"""
        self.y += self.speed


class Game:
    """游戏主类"""
    def __init__(self, root):
        """初始化游戏"""
        self.root = root
        self.root.title("飞机大战")
        self.width = 600
        self.height = 700
        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bg="black")
        self.canvas.pack()
        self.score = 0
        self.game_over = False
        self.game_started = False
        self.player = None
        self.enemies = []
        self.enemy_bullets = []
        self.last_enemy_spawn = 0
        self.enemy_spawn_interval = 1500
        self.keys = {}
        self.setup_controls()
        self.show_start_screen()

    def setup_controls(self):
        """设置键盘控制"""
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)

    def on_key_press(self, event):
        """按键按下事件"""
        self.keys[event.keysym] = True
        if event.keysym == "space" and not self.game_started:
            self.start_game()

    def on_key_release(self, event):
        """按键释放事件"""
        self.keys[event.keysym] = False

    def show_start_screen(self):
        """显示开始界面"""
        self.canvas.create_text(
            self.width // 2, self.height // 2 - 50,
            text="飞机大战", fill="white", font=("Arial", 40, "bold")
        )
        self.canvas.create_text(
            self.width // 2, self.height // 2 + 20,
            text="按空格键开始游戏", fill="yellow", font=("Arial", 16)
        )
        self.canvas.create_text(
            self.width // 2, self.height // 2 + 60,
            text="方向键移动，空格键射击", fill="gray", font=("Arial", 12)
        )

    def start_game(self):
        """开始游戏"""
        self.game_started = True
        self.game_over = False
        self.score = 0
        self.enemies = []
        self.enemy_bullets = []
        self.player = PlayerPlane(self.canvas, self.width, self.height)
        self.player.lives = 3
        self.player.invincible = False
        self.game_loop()

    def game_loop(self):
        """游戏主循环"""
        if self.game_over:
            return
        self.canvas.delete("all")
        self.handle_input()
        self.spawn_enemies()
        self.update_game_objects()
        self.check_collisions()
        self.draw_game_objects()
        self.draw_score()
        self.root.after(16, self.game_loop)

    def handle_input(self):
        """处理输入"""
        if "Left" in self.keys and self.keys["Left"]:
            self.player.move_left()
        if "Right" in self.keys and self.keys["Right"]:
            self.player.move_right()
        if "Up" in self.keys and self.keys["Up"]:
            self.player.move_up()
        if "Down" in self.keys and self.keys["Down"]:
            self.player.move_down()
        if "space" in self.keys and self.keys["space"]:
            self.player.shoot()

    def spawn_enemies(self):
        """生成敌机"""
        current_time = int(time.time() * 1000)
        if current_time - self.last_enemy_spawn >= self.enemy_spawn_interval:
            self.last_enemy_spawn = current_time
            enemy = EnemyPlane(self.canvas, self.width)
            self.enemies.append(enemy)

    def update_game_objects(self):
        """更新游戏对象"""
        self.player.update()
        for enemy in self.enemies[:]:
            enemy.update()
            if enemy.is_off_screen(self.height):
                self.enemies.remove(enemy)
        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if bullet.y > self.height:
                self.enemy_bullets.remove(bullet)

    def check_collisions(self):
        """检测碰撞"""
        for bullet in self.player.bullets[:]:
            for enemy in self.enemies[:]:
                if self.is_collision(bullet, enemy, 10, 25):
                    self.player.bullets.remove(bullet)
                    self.enemies.remove(enemy)
                    self.score += 10
                    break
        if not self.player.invincible:
            for enemy in self.enemies[:]:
                if self.is_collision(self.player, enemy, 20, 25):
                    self.enemies.remove(enemy)
                    self.player.lives -= 1
                    if self.player.lives <= 0:
                        self.end_game()
                    else:
                        self.player.invincible = True
                        self.player.invincible_time = int(time.time() * 1000)
                    break

    def is_collision(self, obj1, obj2, r1, r2):
        """判断两个对象是否碰撞"""
        dx = obj1.x - obj2.x
        dy = obj1.y - obj2.y
        distance = (dx ** 2 + dy ** 2) ** 0.5
        return distance < r1 + r2

    def draw_game_objects(self):
        """绘制游戏对象"""
        self.player.draw()
        for bullet in self.player.bullets:
            bullet.draw()
        for enemy in self.enemies:
            enemy.draw()
        for bullet in self.enemy_bullets:
            bullet.draw()

    def draw_score(self):
        """绘制分数"""
        self.canvas.create_text(
            50, 30, text=f"分数: {self.score}", fill="white", font=("Arial", 16)
        )
        self.canvas.create_text(
            self.width - 50, 30, text=f"生命: {self.player.lives}", fill="white", font=("Arial", 16)
        )

    def end_game(self):
        """结束游戏"""
        self.game_over = True
        self.canvas.create_text(
            self.width // 2, self.height // 2 - 50,
            text="游戏结束", fill="red", font=("Arial", 40, "bold")
        )
        self.canvas.create_text(
            self.width // 2, self.height // 2 + 20,
            text=f"最终分数: {self.score}", fill="white", font=("Arial", 20)
        )
        self.canvas.create_text(
            self.width // 2, self.height // 2 + 60,
            text="按空格键重新开始", fill="yellow", font=("Arial", 16)
        )


def main():
    """主函数"""
    root = tk.Tk()
    game = Game(root)
    root.mainloop()


if __name__ == "__main__":
    main()
