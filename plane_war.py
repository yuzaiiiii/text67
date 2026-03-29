#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
经典单机飞机大战小游戏
使用Python标准库tkinter实现，跨平台兼容
"""

import tkinter as tk
import random
import time
from tkinter import font


class PlayerPlane:
    """
    玩家飞机类（单例模式）
    全局唯一的玩家飞机实例
    """
    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, canvas, x, y):
        if PlayerPlane._initialized:
            return
        PlayerPlane._initialized = True
        
        self.canvas = canvas
        self.x = x
        self.y = y
        self.width = 50
        self.height = 60
        self.speed = 8
        self.health = 1
        self.is_alive = True
        
        self.shape = self._draw_plane()

    def _draw_plane(self):
        """
        绘制玩家飞机
        返回飞机图形对象
        """
        parts = []
        x, y = self.x, self.y
        
        parts.append(self.canvas.create_polygon(
            x, y - 30,
            x - 25, y + 30,
            x + 25, y + 30,
            fill='#4A90E2', outline='#2C5282', width=2
        ))
        
        parts.append(self.canvas.create_polygon(
            x, y - 20,
            x - 15, y + 10,
            x + 15, y + 10,
            fill='#90CDF4', outline='#2B6CB0', width=1
        ))
        
        parts.append(self.canvas.create_oval(
            x - 8, y - 5,
            x + 8, y + 15,
            fill='#F6AD55', outline='#C05621', width=1
        ))
        
        parts.append(self.canvas.create_polygon(
            x - 25, y + 15,
            x - 40, y + 35,
            x - 15, y + 25,
            fill='#2D3748', outline='#1A202C', width=1
        ))
        parts.append(self.canvas.create_polygon(
            x + 25, y + 15,
            x + 40, y + 35,
            x + 15, y + 25,
            fill='#2D3748', outline='#1A202C', width=1
        ))
        
        return parts

    def move_left(self):
        """
        向左移动
        """
        if self.x - self.speed > 30:
            self.x -= self.speed
            self._update_position()

    def move_right(self):
        """
        向右移动
        """
        if self.x + self.speed < 470:
            self.x += self.speed
            self._update_position()

    def move_up(self):
        """
        向上移动
        """
        if self.y - self.speed > 40:
            self.y -= self.speed
            self._update_position()

    def move_down(self):
        """
        向下移动
        """
        if self.y + self.speed < 560:
            self.y += self.speed
            self._update_position()

    def _update_position(self):
        """
        更新飞机位置
        """
        for part in self.shape:
            self.canvas.delete(part)
        self.shape = self._draw_plane()

    def get_bounds(self):
        """
        获取飞机碰撞边界
        返回 (x1, y1, x2, y2)
        """
        return (self.x - 25, self.y - 30, self.x + 25, self.y + 35)

    def destroy(self):
        """
        销毁飞机
        """
        self.is_alive = False
        for part in self.shape:
            self.canvas.delete(part)


class EnemyPlane:
    """
    敌机类
    自动向下移动的敌方飞机
    """
    def __init__(self, canvas):
        self.canvas = canvas
        self.width = 40
        self.height = 40
        self.x = random.randint(40, 460)
        self.y = -40
        self.speed = random.uniform(2, 4)
        self.is_alive = True
        
        self.shape = self._draw_plane()

    def _draw_plane(self):
        """
        绘制敌机
        返回敌机图形对象
        """
        parts = []
        x, y = self.x, self.y
        
        parts.append(self.canvas.create_polygon(
            x, y + 25,
            x - 20, y - 15,
            x + 20, y - 15,
            fill='#E53E3E', outline='#9B2C2C', width=2
        ))
        
        parts.append(self.canvas.create_polygon(
            x, y + 15,
            x - 12, y - 5,
            x + 12, y - 5,
            fill='#FC8181', outline='#C53030', width=1
        ))
        
        parts.append(self.canvas.create_oval(
            x - 6, y - 5,
            x + 6, y + 10,
            fill='#1A202C', outline='#2D3748', width=1
        ))
        
        return parts

    def move(self):
        """
        向下移动
        """
        self.y += self.speed
        self._update_position()
        
        if self.y > 650:
            self.is_alive = False
            self.destroy()

    def _update_position(self):
        """
        更新敌机位置
        """
        for part in self.shape:
            self.canvas.delete(part)
        self.shape = self._draw_plane()

    def get_bounds(self):
        """
        获取敌机碰撞边界
        返回 (x1, y1, x2, y2)
        """
        return (self.x - 20, self.y - 15, self.x + 20, self.y + 25)

    def destroy(self):
        """
        销毁敌机
        """
        for part in self.shape:
            self.canvas.delete(part)


class Bullet:
    """
    子弹类
    玩家发射的子弹
    """
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.speed = 12
        self.is_alive = True
        
        self.shape = self._draw_bullet()

    def _draw_bullet(self):
        """
        绘制子弹
        返回子弹图形对象
        """
        parts = []
        
        parts.append(self.canvas.create_oval(
            self.x - 4, self.y - 10,
            self.x + 4, self.y + 10,
            fill='#F6E05E', outline='#D69E2E', width=1
        ))
        
        parts.append(self.canvas.create_oval(
            self.x - 2, self.y - 6,
            self.x + 2, self.y + 6,
            fill='#FEFCBF', outline=''
        ))
        
        return parts

    def move(self):
        """
        向上移动
        """
        self.y -= self.speed
        self._update_position()
        
        if self.y < -20:
            self.is_alive = False
            self.destroy()

    def _update_position(self):
        """
        更新子弹位置
        """
        for part in self.shape:
            self.canvas.delete(part)
        self.shape = self._draw_bullet()

    def get_bounds(self):
        """
        获取子弹碰撞边界
        返回 (x1, y1, x2, y2)
        """
        return (self.x - 4, self.y - 10, self.x + 4, self.y + 10)

    def destroy(self):
        """
        销毁子弹
        """
        for part in self.shape:
            self.canvas.delete(part)


class Explosion:
    """
    爆炸效果类
    碰撞时显示的爆炸动画
    """
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.lifetime = 20
        self.current_frame = 0
        
        self.shape = self._draw_explosion()

    def _draw_explosion(self):
        """
        绘制爆炸效果
        返回爆炸图形对象
        """
        parts = []
        size = 30 + self.current_frame * 2
        
        colors = ['#F6AD55', '#ED8936', '#DD6B20', '#C05621', '#7B341E']
        
        for i in range(5):
            offset = i * 5
            parts.append(self.canvas.create_oval(
                self.x - size + offset, self.y - size + offset,
                self.x + size - offset, self.y + size - offset,
                fill=colors[i], outline=''
            ))
        
        return parts

    def update(self):
        """
        更新爆炸动画
        """
        self.current_frame += 1
        for part in self.shape:
            self.canvas.delete(part)
        
        if self.current_frame < self.lifetime:
            self.shape = self._draw_explosion()
            return False
        else:
            return True


class PlaneWarGame:
    """
    飞机大战游戏主类
    管理游戏的核心逻辑
    """
    def __init__(self, root):
        self.root = root
        self.root.title("飞机大战")
        self.root.geometry("500x600")
        self.root.resizable(False, False)
        
        self.canvas = tk.Canvas(root, width=500, height=600, bg='#1A1A2E')
        self.canvas.pack()
        
        self.score = 0
        self.game_over = False
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 40
        
        self.bullets = []
        self.enemies = []
        self.explosions = []
        
        self.keys_pressed = set()
        
        self._init_ui()
        self._init_player()
        self._bind_events()
        self._game_loop()

    def _init_ui(self):
        """
        初始化游戏界面
        """
        self.score_font = font.Font(family='SimHei', size=16, weight='bold')
        self.score_label = self.canvas.create_text(
            100, 30,
            text=f'得分: {self.score}',
            fill='#FFFFFF',
            font=self.score_font
        )
        
        self.canvas.create_line(0, 60, 500, 60, fill='#4A5568', width=2)

    def _init_player(self):
        """
        初始化玩家飞机（单例）
        """
        self.player = PlayerPlane(self.canvas, 250, 500)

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
        
        if event.keysym == 'space' and not self.game_over:
            self._fire_bullet()

    def _on_key_release(self, event):
        """
        按键释放事件处理
        """
        if event.keysym in self.keys_pressed:
            self.keys_pressed.remove(event.keysym)

    def _fire_bullet(self):
        """
        发射子弹
        """
        bullet = Bullet(self.canvas, self.player.x, self.player.y - 40)
        self.bullets.append(bullet)

    def _spawn_enemy(self):
        """
        生成敌机
        """
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= self.enemy_spawn_interval:
            enemy = EnemyPlane(self.canvas)
            self.enemies.append(enemy)
            self.enemy_spawn_timer = 0
            
            if self.score > 0 and self.score % 500 == 0:
                self.enemy_spawn_interval = max(15, self.enemy_spawn_interval - 2)

    def _update_player(self):
        """
        更新玩家飞机位置
        """
        if not self.player.is_alive:
            return
            
        if 'Left' in self.keys_pressed or 'a' in self.keys_pressed:
            self.player.move_left()
        if 'Right' in self.keys_pressed or 'd' in self.keys_pressed:
            self.player.move_right()
        if 'Up' in self.keys_pressed or 'w' in self.keys_pressed:
            self.player.move_up()
        if 'Down' in self.keys_pressed or 's' in self.keys_pressed:
            self.player.move_down()

    def _update_bullets(self):
        """
        更新所有子弹
        """
        alive_bullets = []
        for bullet in self.bullets:
            bullet.move()
            if bullet.is_alive:
                alive_bullets.append(bullet)
        self.bullets = alive_bullets

    def _update_enemies(self):
        """
        更新所有敌机
        """
        alive_enemies = []
        for enemy in self.enemies:
            enemy.move()
            if enemy.is_alive:
                alive_enemies.append(enemy)
        self.enemies = alive_enemies

    def _update_explosions(self):
        """
        更新所有爆炸效果
        """
        alive_explosions = []
        for explosion in self.explosions:
            if not explosion.update():
                alive_explosions.append(explosion)
        self.explosions = alive_explosions

    def _check_collisions(self):
        """
        检测碰撞
        """
        for bullet in self.bullets[:]:
            bullet_bounds = bullet.get_bounds()
            for enemy in self.enemies[:]:
                enemy_bounds = enemy.get_bounds()
                if self._is_collision(bullet_bounds, enemy_bounds):
                    bullet.destroy()
                    enemy.destroy()
                    self.bullets.remove(bullet)
                    self.enemies.remove(enemy)
                    self.score += 10
                    self._update_score()
                    explosion = Explosion(self.canvas, enemy.x, enemy.y)
                    self.explosions.append(explosion)
                    break

        if self.player.is_alive:
            player_bounds = self.player.get_bounds()
            for enemy in self.enemies:
                enemy_bounds = enemy.get_bounds()
                if self._is_collision(player_bounds, enemy_bounds):
                    self._player_hit()
                    break

    def _is_collision(self, bounds1, bounds2):
        """
        判断两个矩形是否碰撞
        bounds格式: (x1, y1, x2, y2)
        """
        x1_1, y1_1, x2_1, y2_1 = bounds1
        x1_2, y1_2, x2_2, y2_2 = bounds2
        
        return (x1_1 < x2_2 and x2_1 > x1_2 and
                y1_1 < y2_2 and y2_1 > y1_2)

    def _player_hit(self):
        """
        玩家被击中
        """
        self.player.destroy()
        explosion = Explosion(self.canvas, self.player.x, self.player.y)
        self.explosions.append(explosion)
        self._end_game()

    def _update_score(self):
        """
        更新分数显示
        """
        self.canvas.itemconfig(self.score_label, text=f'得分: {self.score}')

    def _end_game(self):
        """
        游戏结束
        """
        self.game_over = True
        
        game_over_font = font.Font(family='SimHei', size=36, weight='bold')
        score_font = font.Font(family='SimHei', size=24, weight='bold')
        hint_font = font.Font(family='SimHei', size=18)
        
        self.canvas.create_rectangle(50, 200, 450, 400, fill='#1A1A2E', outline='#E53E3E', width=3)
        self.canvas.create_text(250, 250, text='游戏结束', fill='#E53E3E', font=game_over_font)
        self.canvas.create_text(250, 310, text=f'最终得分: {self.score}', fill='#FFFFFF', font=score_font)
        self.canvas.create_text(250, 360, text='按 R 键重新开始', fill='#A0AEC0', font=hint_font)
        
        self.root.bind('r', self._restart_game)

    def _restart_game(self, event=None):
        """
        重新开始游戏
        """
        self.canvas.delete('all')
        
        self.score = 0
        self.game_over = False
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 40
        
        self.bullets = []
        self.enemies = []
        self.explosions = []
        
        PlayerPlane._instance = None
        PlayerPlane._initialized = False
        
        self._init_ui()
        self._init_player()

    def _game_loop(self):
        """
        游戏主循环
        """
        if not self.game_over:
            self._update_player()
            self._update_bullets()
            self._update_enemies()
            self._update_explosions()
            self._spawn_enemy()
            self._check_collisions()
        
        self.root.after(16, self._game_loop)


def main():
    """
    游戏入口函数
    """
    root = tk.Tk()
    game = PlaneWarGame(root)
    root.mainloop()


if __name__ == '__main__':
    main()
