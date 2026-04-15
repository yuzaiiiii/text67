#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
经典单机飞机大战小游戏
使用 Python 标准库 tkinter 实现，跨 Windows/macOS 双平台运行
"""

import tkinter as tk
import random
import time
from tkinter import messagebox


class PlayerPlane:
    """
    玩家飞机类 - 使用单例模式，全局唯一
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls, *args, **kwargs):
        """
        单例模式：确保只有一个实例被创建
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, canvas, x, y):
        """
        初始化玩家飞机
        参数:
            canvas: 画布对象
            x: 初始X坐标
            y: 初始Y坐标
        """
        if PlayerPlane._initialized:
            return
        
        self.canvas = canvas
        self.width = 50
        self.height = 60
        self.x = x
        self.y = y
        self.speed = 8
        self.bullets = []
        self.is_alive = True
        
        self.shape = self.canvas.create_polygon(
            self.x, self.y + self.height,
            self.x + self.width / 2, self.y,
            self.x + self.width, self.y + self.height,
            self.x + self.width / 2, self.y + self.height * 0.7,
            fill='blue', outline='white'
        )
        
        self.cockpit = self.canvas.create_oval(
            self.x + self.width / 2 - 8, self.y + 15,
            self.x + self.width / 2 + 8, self.y + 31,
            fill='lightblue', outline='white'
        )
        
        self.left_wing = self.canvas.create_polygon(
            self.x - 15, self.y + self.height,
            self.x, self.y + self.height * 0.6,
            self.x, self.y + self.height,
            fill='darkblue', outline='white'
        )
        
        self.right_wing = self.canvas.create_polygon(
            self.x + self.width, self.y + self.height,
            self.x + self.width, self.y + self.height * 0.6,
            self.x + self.width + 15, self.y + self.height,
            fill='darkblue', outline='white'
        )
        
        PlayerPlane._initialized = True
    
    def move_left(self):
        """
        向左移动
        """
        if self.x - self.speed >= 0:
            self.x -= self.speed
            self._update_position()
    
    def move_right(self):
        """
        向右移动
        """
        canvas_width = self.canvas.winfo_width()
        if self.x + self.width + self.speed <= canvas_width:
            self.x += self.speed
            self._update_position()
    
    def move_up(self):
        """
        向上移动
        """
        if self.y - self.speed >= 0:
            self.y -= self.speed
            self._update_position()
    
    def move_down(self):
        """
        向下移动
        """
        canvas_height = self.canvas.winfo_height()
        if self.y + self.height + self.speed <= canvas_height:
            self.y += self.speed
            self._update_position()
    
    def _update_position(self):
        """
        更新飞机在画布上的位置
        """
        self.canvas.coords(
            self.shape,
            self.x, self.y + self.height,
            self.x + self.width / 2, self.y,
            self.x + self.width, self.y + self.height,
            self.x + self.width / 2, self.y + self.height * 0.7
        )
        self.canvas.coords(
            self.cockpit,
            self.x + self.width / 2 - 8, self.y + 15,
            self.x + self.width / 2 + 8, self.y + 31
        )
        self.canvas.coords(
            self.left_wing,
            self.x - 15, self.y + self.height,
            self.x, self.y + self.height * 0.6,
            self.x, self.y + self.height
        )
        self.canvas.coords(
            self.right_wing,
            self.x + self.width, self.y + self.height,
            self.x + self.width, self.y + self.height * 0.6,
            self.x + self.width + 15, self.y + self.height
        )
    
    def shoot(self):
        """
        发射子弹
        """
        if self.is_alive:
            bullet_x = self.x + self.width / 2
            bullet_y = self.y
            bullet = Bullet(self.canvas, bullet_x, bullet_y, is_player=True)
            self.bullets.append(bullet)
            return bullet
        return None
    
    def get_bounding_box(self):
        """
        获取碰撞检测边界框
        返回: (x1, y1, x2, y2) 左上角和右下角坐标
        """
        return (
            self.x - 10,
            self.y,
            self.x + self.width + 10,
            self.y + self.height
        )
    
    def destroy(self):
        """
        销毁玩家飞机
        """
        self.is_alive = False
        self.canvas.delete(self.shape)
        self.canvas.delete(self.cockpit)
        self.canvas.delete(self.left_wing)
        self.canvas.delete(self.right_wing)


class EnemyPlane:
    """
    敌机类
    """
    
    def __init__(self, canvas, x, y, enemy_type='normal'):
        """
        初始化敌机
        参数:
            canvas: 画布对象
            x: 初始X坐标
            y: 初始Y坐标
            enemy_type: 敌机类型 ('normal', 'fast', 'big')
        """
        self.canvas = canvas
        self.enemy_type = enemy_type
        
        if enemy_type == 'fast':
            self.width = 35
            self.height = 40
            self.speed = 4
            self.color = 'orange'
            self.points = 20
        elif enemy_type == 'big':
            self.width = 70
            self.height = 80
            self.speed = 1
            self.color = 'darkred'
            self.points = 50
        else:
            self.width = 45
            self.height = 50
            self.speed = 2
            self.color = 'red'
            self.points = 10
        
        self.x = x
        self.y = y
        self.is_alive = True
        
        self.shape = self.canvas.create_polygon(
            self.x + self.width / 2, self.y + self.height,
            self.x, self.y,
            self.x + self.width, self.y,
            fill=self.color, outline='white'
        )
        
        self.cockpit = self.canvas.create_oval(
            self.x + self.width / 2 - 6, self.y + self.height * 0.3,
            self.x + self.width / 2 + 6, self.y + self.height * 0.5,
            fill='yellow', outline='white'
        )
    
    def move(self):
        """
        敌机向下移动
        """
        self.y += self.speed
        self._update_position()
        
        canvas_height = self.canvas.winfo_height()
        if self.y > canvas_height:
            self.is_alive = False
            self.destroy()
    
    def _update_position(self):
        """
        更新敌机在画布上的位置
        """
        self.canvas.coords(
            self.shape,
            self.x + self.width / 2, self.y + self.height,
            self.x, self.y,
            self.x + self.width, self.y
        )
        self.canvas.coords(
            self.cockpit,
            self.x + self.width / 2 - 6, self.y + self.height * 0.3,
            self.x + self.width / 2 + 6, self.y + self.height * 0.5
        )
    
    def get_bounding_box(self):
        """
        获取碰撞检测边界框
        返回: (x1, y1, x2, y2) 左上角和右下角坐标
        """
        return (
            self.x,
            self.y,
            self.x + self.width,
            self.y + self.height
        )
    
    def destroy(self):
        """
        销毁敌机
        """
        self.is_alive = False
        self.canvas.delete(self.shape)
        self.canvas.delete(self.cockpit)


class Bullet:
    """
    子弹类
    """
    
    def __init__(self, canvas, x, y, is_player=True):
        """
        初始化子弹
        参数:
            canvas: 画布对象
            x: 初始X坐标
            y: 初始Y坐标
            is_player: 是否为玩家子弹（True为玩家，False为敌机）
        """
        self.canvas = canvas
        self.x = x
        self.y = y
        self.is_player = is_player
        self.speed = 10 if is_player else 5
        self.width = 6
        self.height = 15
        self.is_alive = True
        
        color = 'yellow' if is_player else 'green'
        self.shape = self.canvas.create_rectangle(
            self.x - self.width / 2, self.y,
            self.x + self.width / 2, self.y + self.height,
            fill=color, outline='white'
        )
    
    def move(self):
        """
        子弹移动（玩家子弹向上，敌机子弹向下）
        """
        if self.is_player:
            self.y -= self.speed
        else:
            self.y += self.speed
        
        self._update_position()
        
        canvas_height = self.canvas.winfo_height()
        if self.y < -self.height or self.y > canvas_height:
            self.is_alive = False
            self.destroy()
    
    def _update_position(self):
        """
        更新子弹在画布上的位置
        """
        self.canvas.coords(
            self.shape,
            self.x - self.width / 2, self.y,
            self.x + self.width / 2, self.y + self.height
        )
    
    def get_bounding_box(self):
        """
        获取碰撞检测边界框
        返回: (x1, y1, x2, y2) 左上角和右下角坐标
        """
        return (
            self.x - self.width / 2,
            self.y,
            self.x + self.width / 2,
            self.y + self.height
        )
    
    def destroy(self):
        """
        销毁子弹
        """
        self.is_alive = False
        self.canvas.delete(self.shape)


class Explosion:
    """
    爆炸效果类
    """
    
    def __init__(self, canvas, x, y):
        """
        初始化爆炸效果
        参数:
            canvas: 画布对象
            x: 爆炸中心X坐标
            y: 爆炸中心Y坐标
        """
        self.canvas = canvas
        self.x = x
        self.y = y
        self.frame = 0
        self.max_frames = 10
        self.is_alive = True
        
        self.shapes = []
        self._create_explosion()
    
    def _create_explosion(self):
        """
        创建爆炸效果图形
        """
        colors = ['yellow', 'orange', 'red', 'white']
        for i in range(8):
            angle = i * 45
            import math
            rad = math.radians(angle)
            dx = math.cos(rad) * 20
            dy = math.sin(rad) * 20
            shape = self.canvas.create_oval(
                self.x + dx - 5, self.y + dy - 5,
                self.x + dx + 5, self.y + dy + 5,
                fill=colors[i % len(colors)], outline=''
            )
            self.shapes.append(shape)
        
        self.center = self.canvas.create_oval(
            self.x - 15, self.y - 15,
            self.x + 15, self.y + 15,
            fill='yellow', outline='orange'
        )
    
    def update(self):
        """
        更新爆炸动画帧
        """
        self.frame += 1
        if self.frame >= self.max_frames:
            self.destroy()
        else:
            scale = 1 + self.frame * 0.1
            alpha = 1 - self.frame / self.max_frames
            for shape in self.shapes:
                self.canvas.itemconfig(shape, state='normal' if alpha > 0 else 'hidden')
    
    def destroy(self):
        """
        销毁爆炸效果
        """
        self.is_alive = False
        for shape in self.shapes:
            self.canvas.delete(shape)
        self.canvas.delete(self.center)


class Game:
    """
    游戏主类
    """
    
    def __init__(self):
        """
        初始化游戏
        """
        self.root = tk.Tk()
        self.root.title("经典飞机大战")
        self.root.resizable(False, False)
        
        self.screen_width = 480
        self.screen_height = 700
        
        self.canvas = tk.Canvas(
            self.root,
            width=self.screen_width,
            height=self.screen_height,
            bg='black',
            highlightthickness=0
        )
        self.canvas.pack()
        
        self.score = 0
        self.game_over = False
        self.is_paused = False
        
        self.player = None
        self.enemies = []
        self.bullets = []
        self.explosions = []
        
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 60
        
        self.shoot_cooldown = 0
        self.shoot_delay = 10
        
        self.keys_pressed = set()
        
        self._create_ui()
        self._bind_events()
        self._init_game()
    
    def _create_ui(self):
        """
        创建游戏UI元素
        """
        self.score_text = self.canvas.create_text(
            10, 10,
            text=f"得分: {self.score}",
            fill='white',
            font=('Arial', 16, 'bold'),
            anchor='nw'
        )
        
        self.game_over_text = None
        self.restart_button = None
    
    def _bind_events(self):
        """
        绑定键盘事件
        """
        self.root.bind('<KeyPress>', self._on_key_press)
        self.root.bind('<KeyRelease>', self._on_key_release)
    
    def _on_key_press(self, event):
        """
        按键按下事件处理
        """
        self.keys_pressed.add(event.keysym)
        
        if event.keysym == 'p' or event.keysym == 'P':
            self._toggle_pause()
        elif event.keysym == 'r' or event.keysym == 'R':
            if self.game_over:
                self._restart_game()
    
    def _on_key_release(self, event):
        """
        按键释放事件处理
        """
        if event.keysym in self.keys_pressed:
            self.keys_pressed.remove(event.keysym)
    
    def _toggle_pause(self):
        """
        切换暂停状态
        """
        if not self.game_over:
            self.is_paused = not self.is_paused
            if self.is_paused:
                self.pause_text = self.canvas.create_text(
                    self.screen_width / 2, self.screen_height / 2,
                    text="游戏暂停\n按 P 继续",
                    fill='yellow',
                    font=('Arial', 24, 'bold'),
                    justify='center'
                )
            else:
                if hasattr(self, 'pause_text'):
                    self.canvas.delete(self.pause_text)
    
    def _init_game(self):
        """
        初始化游戏状态
        """
        self.score = 0
        self.game_over = False
        self.is_paused = False
        self.enemies = []
        self.bullets = []
        self.explosions = []
        self.enemy_spawn_timer = 0
        self.shoot_cooldown = 0
        
        PlayerPlane._instance = None
        PlayerPlane._initialized = False
        
        self.player = PlayerPlane(
            self.canvas,
            self.screen_width / 2 - 25,
            self.screen_height - 100
        )
        
        self._update_score_display()
        
        if self.game_over_text:
            self.canvas.delete(self.game_over_text)
            self.game_over_text = None
    
    def _spawn_enemy(self):
        """
        生成敌机
        """
        self.enemy_spawn_timer += 1
        
        if self.enemy_spawn_timer >= self.enemy_spawn_interval:
            self.enemy_spawn_timer = 0
            
            rand = random.random()
            if rand < 0.1:
                enemy_type = 'big'
            elif rand < 0.3:
                enemy_type = 'fast'
            else:
                enemy_type = 'normal'
            
            if enemy_type == 'big':
                x = random.randint(0, self.screen_width - 70)
            elif enemy_type == 'fast':
                x = random.randint(0, self.screen_width - 35)
            else:
                x = random.randint(0, self.screen_width - 45)
            
            enemy = EnemyPlane(self.canvas, x, -60, enemy_type)
            self.enemies.append(enemy)
    
    def _update_player(self):
        """
        更新玩家飞机状态
        """
        if not self.player or not self.player.is_alive:
            return
        
        if 'Left' in self.keys_pressed or 'a' in self.keys_pressed or 'A' in self.keys_pressed:
            self.player.move_left()
        if 'Right' in self.keys_pressed or 'd' in self.keys_pressed or 'D' in self.keys_pressed:
            self.player.move_right()
        if 'Up' in self.keys_pressed or 'w' in self.keys_pressed or 'W' in self.keys_pressed:
            self.player.move_up()
        if 'Down' in self.keys_pressed or 's' in self.keys_pressed or 'S' in self.keys_pressed:
            self.player.move_down()
        
        self.shoot_cooldown -= 1
        if self.shoot_cooldown <= 0:
            if 'space' in self.keys_pressed:
                bullet = self.player.shoot()
                if bullet:
                    self.bullets.append(bullet)
                self.shoot_cooldown = self.shoot_delay
    
    def _update_enemies(self):
        """
        更新敌机状态
        """
        for enemy in self.enemies[:]:
            if enemy.is_alive:
                enemy.move()
            else:
                self.enemies.remove(enemy)
    
    def _update_bullets(self):
        """
        更新子弹状态
        """
        for bullet in self.bullets[:]:
            if bullet.is_alive:
                bullet.move()
            else:
                self.bullets.remove(bullet)
    
    def _update_explosions(self):
        """
        更新爆炸效果
        """
        for explosion in self.explosions[:]:
            if explosion.is_alive:
                explosion.update()
            else:
                self.explosions.remove(explosion)
    
    def _check_collisions(self):
        """
        碰撞检测
        """
        if not self.player or not self.player.is_alive:
            return
        
        player_box = self.player.get_bounding_box()
        
        for enemy in self.enemies[:]:
            if not enemy.is_alive:
                continue
            
            enemy_box = enemy.get_bounding_box()
            
            if self._is_colliding(player_box, enemy_box):
                self._create_explosion(
                    self.player.x + self.player.width / 2,
                    self.player.y + self.player.height / 2
                )
                self.player.destroy()
                self._game_over()
                return
        
        for bullet in self.bullets[:]:
            if not bullet.is_alive or not bullet.is_player:
                continue
            
            bullet_box = bullet.get_bounding_box()
            
            for enemy in self.enemies[:]:
                if not enemy.is_alive:
                    continue
                
                enemy_box = enemy.get_bounding_box()
                
                if self._is_colliding(bullet_box, enemy_box):
                    self._create_explosion(
                        enemy.x + enemy.width / 2,
                        enemy.y + enemy.height / 2
                    )
                    enemy.destroy()
                    bullet.destroy()
                    
                    self.score += enemy.points
                    self._update_score_display()
                    
                    if self.enemy_spawn_interval > 20:
                        self.enemy_spawn_interval = max(20, 60 - self.score // 100)
                    
                    break
    
    def _is_colliding(self, box1, box2):
        """
        检测两个矩形是否碰撞
        参数:
            box1: 第一个矩形 (x1, y1, x2, y2)
            box2: 第二个矩形 (x1, y1, x2, y2)
        返回: True表示碰撞，False表示未碰撞
        """
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2
        
        return not (x2_1 < x1_2 or x1_1 > x2_2 or y2_1 < y1_2 or y1_1 > y2_2)
    
    def _create_explosion(self, x, y):
        """
        创建爆炸效果
        """
        explosion = Explosion(self.canvas, x, y)
        self.explosions.append(explosion)
    
    def _update_score_display(self):
        """
        更新分数显示
        """
        self.canvas.itemconfig(self.score_text, text=f"得分: {self.score}")
    
    def _game_over(self):
        """
        游戏结束
        """
        self.game_over = True
        
        self.game_over_text = self.canvas.create_text(
            self.screen_width / 2, self.screen_height / 2 - 50,
            text=f"游戏结束!\n最终得分: {self.score}\n\n按 R 重新开始",
            fill='red',
            font=('Arial', 24, 'bold'),
            justify='center'
        )
    
    def _restart_game(self):
        """
        重新开始游戏
        """
        self.canvas.delete('all')
        PlayerPlane._instance = None
        PlayerPlane._initialized = False
        self._create_ui()
        self._init_game()
    
    def _game_loop(self):
        """
        游戏主循环
        """
        if not self.game_over and not self.is_paused:
            self._spawn_enemy()
            self._update_player()
            self._update_enemies()
            self._update_bullets()
            self._update_explosions()
            self._check_collisions()
        
        self.root.after(16, self._game_loop)
    
    def start(self):
        """
        启动游戏
        """
        self._game_loop()
        self.root.mainloop()


def main():
    """
    主函数
    """
    game = Game()
    game.start()


if __name__ == '__main__':
    main()
