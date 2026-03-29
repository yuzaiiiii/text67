#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
经典单机飞机大战小游戏
支持Windows/macOS双系统无差别运行
使用Python内置tkinter库实现，无第三方依赖
"""

import tkinter as tk
from tkinter import messagebox
import random
import time
import threading


class PlayerPlane:
    """
    玩家飞机类 - 单例模式
    全局只能有一个玩家飞机实例，确保游戏中只有一个玩家
    """
    _instance = None  # 单例实例
    _lock = threading.Lock()  # 线程锁，确保线程安全

    def __new__(cls, *args, **kwargs):
        """
        单例模式实现，确保全局只有一个玩家飞机实例
        """
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, canvas, x, y):
        """
        初始化玩家飞机
        参数:
            canvas: 游戏画布对象
            x: 初始x坐标
            y: 初始y坐标
        """
        if not hasattr(self, 'initialized'):  # 防止重复初始化
            self.canvas = canvas
            self.width = 40
            self.height = 50
            self.x = x
            self.y = y
            self.speed = 8
            self.hp = 100  # 生命值
            self.bullets = []  # 存储发射的子弹
            self.image = self._create_plane()  # 创建飞机图形
            self.initialized = True

    def _create_plane(self):
        """
        在画布上创建飞机图形
        返回: 飞机图形的画布ID
        """
        return self.canvas.create_polygon(
            self.x, self.y + self.height,
            self.x + self.width / 2, self.y,
            self.x + self.width, self.y + self.height,
            fill='blue', outline='white'
        )

    def move(self, dx, dy):
        """
        移动飞机
        参数:
            dx: x方向移动距离
            dy: y方向移动距离
        """
        # 边界检测，防止飞机移出屏幕
        if 0 <= self.x + dx <= self.canvas.winfo_width() - self.width:
            self.x += dx
        if 0 <= self.y + dy <= self.canvas.winfo_height() - self.height:
            self.y += dy
        # 更新画布上的飞机位置
        self.canvas.coords(
            self.image,
            self.x, self.y + self.height,
            self.x + self.width / 2, self.y,
            self.x + self.width, self.y + self.height
        )

    def shoot(self):
        """
        发射子弹
        """
        bullet_x = self.x + self.width / 2
        bullet_y = self.y
        self.bullets.append(Bullet(self.canvas, bullet_x, bullet_y, is_player=True))

    def get_position(self):
        """
        获取飞机当前位置
        返回: (x坐标, y坐标, 宽度, 高度)
        """
        return (self.x, self.y, self.width, self.height)

    def take_damage(self, damage):
        """
        飞机受到伤害
        参数:
            damage: 伤害值
        """
        self.hp -= damage
        if self.hp <= 0:
            self.destroy()

    def destroy(self):
        """
        销毁飞机
        """
        if self.image is not None:
            self.canvas.delete(self.image)
            self.image = None


class EnemyPlane:
    """
    敌机类
    自动向下移动，有一定概率发射子弹
    """
    def __init__(self, canvas, x, y):
        """
        初始化敌机
        参数:
            canvas: 游戏画布
            x: 初始x坐标
            y: 初始y坐标
        """
        self.canvas = canvas
        self.width = 30
        self.height = 40
        self.x = x
        self.y = y
        self.speed = 3
        self.hp = 50  # 生命值
        self.bullets = []  # 存储发射的子弹
        self.last_shot_time = 0
        self.image = self._create_plane()

    def _create_plane(self):
        """
        在画布上创建敌机图形
        返回: 敌机图形的画布ID
        """
        return self.canvas.create_polygon(
            self.x, self.y,
            self.x + self.width / 2, self.y + self.height,
            self.x + self.width, self.y,
            fill='red', outline='white'
        )

    def move(self):
        """
        敌机自动向下移动
        """
        self.y += self.speed
        # 更新画布上的敌机位置
        self.canvas.coords(
            self.image,
            self.x, self.y,
            self.x + self.width / 2, self.y + self.height,
            self.x + self.width, self.y
        )

    def shoot(self):
        """
        敌机发射子弹
        """
        current_time = time.time()
        if current_time - self.last_shot_time > 1.5:  # 每1.5秒发射一次子弹
            bullet_x = self.x + self.width / 2
            bullet_y = self.y + self.height
            self.bullets.append(Bullet(self.canvas, bullet_x, bullet_y, is_player=False))
            self.last_shot_time = current_time

    def get_position(self):
        """
        获取敌机当前位置
        返回: (x坐标, y坐标, 宽度, 高度)
        """
        return (self.x, self.y, self.width, self.height)

    def take_damage(self, damage):
        """
        敌机受到伤害
        参数:
            damage: 伤害值
        """
        self.hp -= damage
        if self.hp <= 0:
            self.destroy()

    def destroy(self):
        """
        销毁敌机
        """
        if self.image is not None:
            self.canvas.delete(self.image)
            self.image = None


class Bullet:
    """
    子弹类
    处理玩家子弹和敌机子弹的移动和绘制
    """
    def __init__(self, canvas, x, y, is_player=True):
        """
        初始化子弹
        参数:
            canvas: 游戏画布
            x: 初始x坐标
            y: 初始y坐标
            is_player: 是否是玩家子弹（True:玩家 False:敌机）
        """
        self.canvas = canvas
        self.x = x
        self.y = y
        self.width = 4
        self.height = 15
        self.speed = 10 if is_player else -8  # 玩家子弹向上，敌机子弹向下
        self.damage = 50
        self.is_player = is_player
        self.image = self._create_bullet()

    def _create_bullet(self):
        """
        在画布上创建子弹图形
        返回: 子弹图形的画布ID
        """
        return self.canvas.create_rectangle(
            self.x - self.width/2, self.y - self.height/2,
            self.x + self.width/2, self.y + self.height/2,
            fill='yellow' if self.is_player else 'orange',
            outline='white'
        )

    def move(self):
        """
        子弹移动
        """
        self.y -= self.speed
        # 更新画布上的子弹位置
        if self.image is not None:
            self.canvas.coords(
                self.image,
                self.x - self.width/2, self.y - self.height/2,
                self.x + self.width/2, self.y + self.height/2
            )

    def get_position(self):
        """
        获取子弹当前位置
        返回: (x坐标, y坐标, 宽度, 高度)
        """
        return (self.x, self.y, self.width, self.height)

    def destroy(self):
        """
        销毁子弹
        """
        if self.image is not None:
            self.canvas.delete(self.image)
            self.image = None


class GameManager:
    """
    游戏管理器类
    负责管理游戏流程、对象更新和碰撞检测
    """
    def __init__(self, root):
        """
        初始化游戏管理器
        参数:
            root: Tkinter根窗口
        """
        self.root = root
        self.root.title("飞机大战")
        self.root.geometry("400x600")
        self.root.resizable(False, False)
        
        # 创建游戏画布
        self.canvas = tk.Canvas(root, bg='black', width=400, height=600)
        self.canvas.pack()
        
        # 游戏状态
        self.is_running = False
        self.score = 0
        self.game_over = False
        
        # 游戏对象
        self.player_plane = None
        self.enemy_planes = []
        self.last_enemy_spawn_time = 0
        
        # 初始化玩家飞机
        self._init_player_plane()
        
        # 绑定键盘事件
        self._bind_key_events()
        
        # 初始化游戏
        self._init_game()

    def _init_player_plane(self):
        """
        初始化玩家飞机（单例）
        """
        self.player_plane = PlayerPlane(self.canvas, 180, 500)

    def _bind_key_events(self):
        """
        绑定键盘事件
        """
        self.root.bind("<KeyPress>", self._on_key_press)
        self.root.bind("<KeyRelease>", self._on_key_release)
        # 持续移动的按键状态
        self.keys_pressed = set()

    def _on_key_press(self, event):
        """
        按键按下事件处理
        """
        self.keys_pressed.add(event.keysym)
        if event.keysym == 'space':
            self.player_plane.shoot()

    def _on_key_release(self, event):
        """
        按键释放事件处理
        """
        self.keys_pressed.discard(event.keysym)

    def _init_game(self):
        """
        初始化游戏
        """
        self.is_running = True
        # 启动游戏循环线程
        threading.Thread(target=self._game_loop, daemon=True).start()

    def _game_loop(self):
        """
        游戏主循环
        """
        while self.is_running and not self.game_over:
            try:
                # 更新游戏对象
                self._update()
                # 检测碰撞
                self._check_collisions()
                # 生成敌机
                self._spawn_enemies()
                # 延迟控制帧率
                time.sleep(0.016)  # 约60fps
            except Exception as e:
                print(f"游戏循环错误: {e}")
                break

    def _update(self):
        """
        更新所有游戏对象的状态
        """
        # 更新玩家飞机位置
        self._update_player_movement()
        
        # 更新玩家子弹
        for bullet in self.player_plane.bullets[:]:
            if bullet.image is None:
                self.player_plane.bullets.remove(bullet)
                continue
            bullet.move()
            if bullet.y < -20:
                bullet.destroy()
                self.player_plane.bullets.remove(bullet)
        
        # 更新敌机和敌机子弹
        for enemy in self.enemy_planes[:]:
            if enemy.image is None:
                self.enemy_planes.remove(enemy)
                continue
            enemy.move()
            # 敌机随机发射子弹
            if random.random() < 0.01:
                enemy.shoot()
            
            # 更新敌机子弹
            for bullet in enemy.bullets[:]:
                if bullet.image is None:
                    enemy.bullets.remove(bullet)
                    continue
                bullet.move()
                if bullet.y > 620:
                    bullet.destroy()
                    enemy.bullets.remove(bullet)
            
            # 敌机超出屏幕范围则移除
            if enemy.y > 650:
                enemy.destroy()
                self.enemy_planes.remove(enemy)

    def _update_player_movement(self):
        """
        更新玩家飞机的移动
        """
        if self.player_plane.image is None:
            return
            
        dx = 0
        dy = 0
        if 'Left' in self.keys_pressed or 'a' in self.keys_pressed:
            dx = -self.player_plane.speed
        if 'Right' in self.keys_pressed or 'd' in self.keys_pressed:
            dx = self.player_plane.speed
        if 'Up' in self.keys_pressed or 'w' in self.keys_pressed:
            dy = -self.player_plane.speed
        if 'Down' in self.keys_pressed or 's' in self.keys_pressed:
            dy = self.player_plane.speed
        
        if dx != 0 or dy != 0:
            self.player_plane.move(dx, dy)

    def _spawn_enemies(self):
        """
        生成敌机
        """
        current_time = time.time()
        if current_time - self.last_enemy_spawn_time > 1.2:  # 每1.2秒生成一个敌机
            x = random.randint(20, 350)
            enemy = EnemyPlane(self.canvas, x, -50)
            self.enemy_planes.append(enemy)
            self.last_enemy_spawn_time = current_time

    def _check_collisions(self):
        """
        检测所有碰撞
        """
        if self.player_plane.image is None:
            return
            
        # 玩家子弹与敌机的碰撞
        for bullet in self.player_plane.bullets[:]:
            if bullet.image is None:
                continue
            bx, by, bw, bh = bullet.get_position()
            for enemy in self.enemy_planes[:]:
                if enemy.image is None:
                    continue
                ex, ey, ew, eh = enemy.get_position()
                if (bx > ex and bx < ex + ew and
                    by > ey and by < ey + eh):
                    enemy.take_damage(bullet.damage)
                    bullet.destroy()
                    if bullet in self.player_plane.bullets:
                        self.player_plane.bullets.remove(bullet)
                    if enemy.hp <= 0:
                        self.score += 100
                        enemy.destroy()
                        if enemy in self.enemy_planes:
                            self.enemy_planes.remove(enemy)
                    break
        
        # 敌机子弹与玩家的碰撞
        for enemy in self.enemy_planes[:]:
            if enemy.image is None:
                continue
            for bullet in enemy.bullets[:]:
                if bullet.image is None:
                    continue
                bx, by, bw, bh = bullet.get_position()
                px, py, pw, ph = self.player_plane.get_position()
                if (bx > px and bx < px + pw and
                    by > py and by < py + ph):
                    self.player_plane.take_damage(bullet.damage)
                    bullet.destroy()
                    if bullet in enemy.bullets:
                        enemy.bullets.remove(bullet)
                    if self.player_plane.hp <= 0:
                        self._game_over()
                    break
        
        # 敌机与玩家的碰撞
        for enemy in self.enemy_planes[:]:
            if enemy.image is None:
                continue
            ex, ey, ew, eh = enemy.get_position()
            px, py, pw, ph = self.player_plane.get_position()
            if (ex < px + pw and ex + ew > px and
                ey < py + ph and ey + eh > py):
                self.player_plane.take_damage(50)
                enemy.take_damage(50)
                if enemy.hp <= 0:
                    enemy.destroy()
                    if enemy in self.enemy_planes:
                        self.enemy_planes.remove(enemy)
                if self.player_plane.hp <= 0:
                    self._game_over()
                break

    def _game_over(self):
        """
        游戏结束处理
        """
        self.game_over = True
        self.is_running = False
        self.root.after(0, self._show_game_over_dialog)

    def _show_game_over_dialog(self):
        """
        显示游戏结束对话框
        """
        result = messagebox.askyesno("游戏结束", f"得分: {self.score}\n是否重新开始？")
        if result:
            self._restart_game()
        else:
            self.root.destroy()

    def _restart_game(self):
        """
        重新开始游戏
        """
        # 清除所有游戏对象
        self.canvas.delete("all")
        
        # 重置游戏状态
        self.is_running = False
        self.score = 0
        self.game_over = False
        self.enemy_planes = []
        PlayerPlane._instance = None  # 重置单例
        
        # 重新初始化玩家飞机
        self._init_player_plane()
        
        # 重新启动游戏
        self._init_game()


# 启动游戏
if __name__ == "__main__":
    root = tk.Tk()
    game = GameManager(root)
    root.mainloop()