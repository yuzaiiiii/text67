#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
经典单机飞机大战小游戏
使用 Python 标准库 tkinter 实现，跨 Windows/macOS 双平台运行

版本: 2.0.0
更新内容:
    - 修复单例模式线程安全问题
    - 完善异常处理机制
    - 添加日志记录
    - 优化代码结构
"""

import tkinter as tk
import random
import threading
import logging
import sys
import traceback
from tkinter import messagebox
from typing import Optional, Tuple, List

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class GameException(Exception):
    """
    游戏自定义异常基类
    用于统一处理游戏相关的异常
    """
    pass


class CanvasError(GameException):
    """
    画布操作异常
    当画布对象无效或画布操作失败时抛出
    """
    pass


class InvalidPositionError(GameException):
    """
    无效位置异常
    当坐标超出有效范围时抛出
    """
    pass


class InvalidTypeError(GameException):
    """
    无效类型异常
    当传入的类型参数无效时抛出
    """
    pass


class InvalidArgumentError(GameException):
    """
    无效参数异常
    当传入的参数值无效时抛出
    """
    pass


class GameStateError(GameException):
    """
    游戏状态异常
    当游戏状态不符合预期时抛出
    """
    pass


def validate_canvas(canvas, param_name: str = "canvas") -> None:
    """
    验证画布对象是否有效（鸭子类型检查）
    
    检查对象是否具有画布所需的关键方法：
    - winfo_width()
    - winfo_height()
    - create_polygon()
    - create_oval()
    - create_rectangle()
    - coords()
    - delete()
    
    参数:
        canvas: 待验证的画布对象
        param_name: 参数名称，用于错误消息
    
    异常:
        CanvasError: 当画布对象为 None 或缺少必要方法时
    """
    if canvas is None:
        raise CanvasError(f"{param_name} 不能为 None")
    
    required_methods = [
        'winfo_width', 'winfo_height',
        'create_polygon', 'create_oval', 'create_rectangle',
        'coords', 'delete'
    ]
    
    missing_methods = []
    for method in required_methods:
        if not hasattr(canvas, method) or not callable(getattr(canvas, method, None)):
            missing_methods.append(method)
    
    if missing_methods:
        raise CanvasError(
            f"{param_name} 缺少必要的画布方法: {missing_methods}"
        )


def validate_position(x: float, y: float, min_x: float = 0, max_x: float = float('inf'),
                      min_y: float = 0, max_y: float = float('inf'),
                      param_name: str = "坐标") -> None:
    """
    验证坐标是否在有效范围内
    
    参数:
        x: X坐标
        y: Y坐标
        min_x: X坐标最小值
        max_x: X坐标最大值
        min_y: Y坐标最小值
        max_y: Y坐标最大值
        param_name: 参数名称，用于错误消息
    
    异常:
        InvalidPositionError: 当坐标超出有效范围时
        InvalidArgumentError: 当坐标不是数字类型时
    """
    if not isinstance(x, (int, float)):
        raise InvalidArgumentError(f"{param_name} X 必须是数字类型，实际类型: {type(x).__name__}")
    
    if not isinstance(y, (int, float)):
        raise InvalidArgumentError(f"{param_name} Y 必须是数字类型，实际类型: {type(y).__name__}")
    
    if x < min_x or x > max_x:
        raise InvalidPositionError(
            f"{param_name} X={x} 超出有效范围 [{min_x}, {max_x}]"
        )
    
    if y < min_y or y > max_y:
        raise InvalidPositionError(
            f"{param_name} Y={y} 超出有效范围 [{min_y}, {max_y}]"
        )


def validate_enemy_type(enemy_type: str) -> None:
    """
    验证敌机类型是否有效
    
    参数:
        enemy_type: 敌机类型
    
    有效类型:
        - 'normal': 普通敌机
        - 'fast': 快速敌机
        - 'big': 大型敌机
    
    异常:
        InvalidTypeError: 当敌机类型无效时
    """
    valid_types = ['normal', 'fast', 'big']
    
    if not isinstance(enemy_type, str):
        raise InvalidTypeError(f"敌机类型必须是字符串类型，实际类型: {type(enemy_type).__name__}")
    
    if enemy_type not in valid_types:
        raise InvalidTypeError(
            f"无效的敌机类型: '{enemy_type}'，有效类型: {valid_types}"
        )


def validate_numeric(value, param_name: str, min_value: float = float('-inf'),
                      max_value: float = float('inf')) -> None:
    """
    验证数值参数是否在有效范围内
    
    参数:
        value: 待验证的数值
        param_name: 参数名称
        min_value: 最小值
        max_value: 最大值
    
    异常:
        InvalidArgumentError: 当参数不是数字类型或超出范围时
    """
    if not isinstance(value, (int, float)):
        raise InvalidArgumentError(
            f"{param_name} 必须是数字类型，实际类型: {type(value).__name__}"
        )
    
    if value < min_value or value > max_value:
        raise InvalidArgumentError(
            f"{param_name}={value} 超出有效范围 [{min_value}, {max_value}]"
        )


class SingletonMeta(type):
    """
    单例元类 - 用于实现线程安全的单例模式
    
    工作原理:
        元类控制类的实例化过程。当调用 PlayerPlane(...) 时，
        实际上是调用元类的 __call__ 方法。我们在 __call__ 中
        控制实例化逻辑，确保:
        1. 只创建一个实例
        2. __init__ 只被调用一次
        3. 线程安全
    
    实现机制:
        - 使用双重检查锁定模式（Double-Checked Locking）
        - 在 __call__ 中完全控制实例化流程
        - 实例已存在时直接返回，不调用 __new__ 和 __init__
    """
    
    _instances: dict = {}
    _locks: dict = {}
    _initialized: dict = {}
    
    def __call__(cls, *args, **kwargs):
        """
        控制类的实例化过程
        
        这是单例模式的核心方法。当执行 PlayerPlane(canvas, x, y) 时，
        Python 会调用此方法。
        
        执行流程:
            1. 第一次检查（无锁）：实例是否已存在？
               - 存在 → 直接返回实例（不调用 __new__ 和 __init__）
               - 不存在 → 继续
            
            2. 获取类锁：确保线程安全
            
            3. 第二次检查（锁内）：实例是否已存在？
               - 存在 → 直接返回实例
               - 不存在 → 继续
            
            4. 创建实例：调用 type.__call__，这会依次调用:
               - cls.__new__(cls, *args, **kwargs) → 创建实例
               - instance.__init__(*args, **kwargs) → 初始化实例
            
            5. 存储实例：记录已创建的实例和初始化状态
        
        参数:
            *args: 传递给类构造函数的位置参数
            **kwargs: 传递给类构造函数的关键字参数
        
        返回:
            唯一的类实例
        """
        if cls not in cls._instances:
            if cls not in cls._locks:
                cls._locks[cls] = threading.Lock()
            
            with cls._locks[cls]:
                if cls not in cls._instances:
                    logger.info(f"[元类] 创建 {cls.__name__} 的单例实例")
                    instance = super().__call__(*args, **kwargs)
                    cls._instances[cls] = instance
                    cls._initialized[cls] = True
                    return instance
        
        logger.debug(f"[元类] 返回已存在的 {cls.__name__} 实例")
        return cls._instances[cls]
    
    @classmethod
    def reset(cls, target_class: type) -> None:
        """
        重置指定类的单例实例（线程安全）
        
        此方法用于游戏重新开始时，允许创建新的玩家飞机实例。
        
        参数:
            target_class: 要重置的类（如 PlayerPlane）
        
        线程安全:
            使用类锁确保重置操作的原子性
        """
        if target_class in cls._locks:
            with cls._locks[target_class]:
                if target_class in cls._instances:
                    del cls._instances[target_class]
                if target_class in cls._initialized:
                    del cls._initialized[target_class]
                logger.info(f"[元类] 已重置 {target_class.__name__} 的单例实例")
    
    @classmethod
    def get_instance(cls, target_class: type) -> Optional[object]:
        """
        获取指定类的当前单例实例（不创建新实例）
        
        参数:
            target_class: 要获取实例的类
        
        返回:
            Optional[object]: 如果实例已存在则返回，否则返回 None
        """
        return cls._instances.get(target_class)
    
    @classmethod
    def is_initialized(cls, target_class: type) -> bool:
        """
        检查指定类是否已初始化
        
        参数:
            target_class: 要检查的类
        
        返回:
            bool: 是否已初始化
        """
        return cls._initialized.get(target_class, False)


class PlayerPlane(metaclass=SingletonMeta):
    """
    玩家飞机类 - 使用元类实现线程安全的单例模式，全局唯一
    
    单例模式实现说明:
        - 使用 SingletonMeta 元类控制实例化过程
        - 元类的 __call__ 方法确保只创建一个实例
        - 实例已存在时，__new__ 和 __init__ 都不会被调用
        - 完全线程安全，支持多线程环境
    
    与旧实现的关键区别:
        旧实现:
            p2 = PlayerPlane(...) → __new__ 返回已有实例 → __init__ 仍被调用
                                                                  ↓
                                                      检查 _initialized 标志
                                                                  ↓
                                                      提前 return（但 __init__ 已执行）
        
        新实现（元类方案）:
            p2 = PlayerPlane(...) → 元类 __call__ 检查实例已存在
                                                  ↓
                                          直接返回已有实例
                                                  ↓
                              __new__ 和 __init__ 都不会被调用！
    """
    
    def __init__(self, canvas: tk.Canvas, x: float, y: float):
        """
        初始化玩家飞机
        
        重要说明:
            由于使用了元类单例模式，此方法只会被调用一次！
            当实例已存在时，元类的 __call__ 会直接返回已有实例，
            不会调用此 __init__ 方法。
        
        参数:
            canvas: 画布对象，用于绘制飞机
            x: 初始X坐标
            y: 初始Y坐标
        
        异常:
            CanvasError: 当画布对象无效时
            InvalidPositionError: 当坐标超出有效范围时
        """
        logger.info(f"[PlayerPlane.__init__] 开始初始化，位置: ({x}, {y})")
        
        try:
            validate_canvas(canvas, "canvas")
            validate_position(x, y, param_name="玩家飞机坐标")
            
            self.canvas = canvas
            self.width = 50
            self.height = 60
            
            canvas_width = canvas.winfo_width()
            canvas_height = canvas.winfo_height()
            
            if canvas_width > 0:
                max_x = canvas_width - self.width
                if x > max_x:
                    raise InvalidPositionError(f"X坐标 {x} 超出有效范围 [0, {max_x}]")
            
            if canvas_height > 0:
                max_y = canvas_height - self.height
                if y > max_y:
                    raise InvalidPositionError(f"Y坐标 {y} 超出有效范围 [0, {max_y}]")
            
            self.x = x
            self.y = y
            self.speed = 8
            self.bullets: List['Bullet'] = []
            self.is_alive = True
            
            self._init_count = 1
            
            self.shape: int = self.canvas.create_polygon(
                self.x, self.y + self.height,
                self.x + self.width / 2, self.y,
                self.x + self.width, self.y + self.height,
                self.x + self.width / 2, self.y + self.height * 0.7,
                fill='blue', outline='white'
            )
            
            self.cockpit: int = self.canvas.create_oval(
                self.x + self.width / 2 - 8, self.y + 15,
                self.x + self.width / 2 + 8, self.y + 31,
                fill='lightblue', outline='white'
            )
            
            self.left_wing: int = self.canvas.create_polygon(
                self.x - 15, self.y + self.height,
                self.x, self.y + self.height * 0.6,
                self.x, self.y + self.height,
                fill='darkblue', outline='white'
            )
            
            self.right_wing: int = self.canvas.create_polygon(
                self.x + self.width, self.y + self.height,
                self.x + self.width, self.y + self.height * 0.6,
                self.x + self.width + 15, self.y + self.height,
                fill='darkblue', outline='white'
            )
            
            logger.info(f"[PlayerPlane.__init__] 初始化完成，位置: ({x}, {y})")
            
        except (CanvasError, InvalidPositionError, InvalidArgumentError) as e:
            logger.error(f"参数验证失败: {e}")
            raise
        except Exception as e:
            logger.error(f"玩家飞机初始化失败: {e}")
            raise GameException(f"玩家飞机初始化失败: {e}") from e
    
    @classmethod
    def reset_instance(cls) -> None:
        """
        重置单例实例（用于游戏重新开始）
        
        此方法委托给元类的 reset 方法，确保线程安全地重置实例。
        
        注意:
            此方法应该在游戏重新开始时调用，
            以确保可以创建新的玩家飞机实例
        """
        SingletonMeta.reset(cls)
    
    @classmethod
    def get_instance(cls) -> Optional['PlayerPlane']:
        """
        获取当前单例实例（不创建新实例）
        
        返回:
            Optional[PlayerPlane]: 如果实例已存在则返回，否则返回 None
        """
        return SingletonMeta.get_instance(cls)
    
    @classmethod
    def is_initialized(cls) -> bool:
        """
        检查类是否已初始化
        
        返回:
            bool: 是否已创建过实例
        """
        return SingletonMeta.is_initialized(cls)
    
    def move_left(self) -> None:
        """
        向左移动
        
        边界检查:
            确保飞机不会移出左边界
        """
        try:
            if self.x - self.speed >= 0:
                self.x -= self.speed
                self._update_position()
        except Exception as e:
            logger.error(f"向左移动失败: {e}")
    
    def move_right(self) -> None:
        """
        向右移动
        
        边界检查:
            确保飞机不会移出右边界
        """
        try:
            canvas_width = self.canvas.winfo_width()
            if self.x + self.width + self.speed <= canvas_width:
                self.x += self.speed
                self._update_position()
        except Exception as e:
            logger.error(f"向右移动失败: {e}")
    
    def move_up(self) -> None:
        """
        向上移动
        
        边界检查:
            确保飞机不会移出上边界
        """
        try:
            if self.y - self.speed >= 0:
                self.y -= self.speed
                self._update_position()
        except Exception as e:
            logger.error(f"向上移动失败: {e}")
    
    def move_down(self) -> None:
        """
        向下移动
        
        边界检查:
            确保飞机不会移出下边界
        """
        try:
            canvas_height = self.canvas.winfo_height()
            if self.y + self.height + self.speed <= canvas_height:
                self.y += self.speed
                self._update_position()
        except Exception as e:
            logger.error(f"向下移动失败: {e}")
    
    def _update_position(self) -> None:
        """
        更新飞机在画布上的位置
        
        异常处理:
            捕获画布操作异常，防止游戏崩溃
        """
        try:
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
        except tk.TclError as e:
            logger.warning(f"更新飞机位置时画布错误（可能已被销毁）: {e}")
        except Exception as e:
            logger.error(f"更新飞机位置失败: {e}")
    
    def shoot(self) -> Optional['Bullet']:
        """
        发射子弹
        
        返回:
            Optional[Bullet]: 如果成功发射返回子弹对象，否则返回 None
        
        条件:
            - 飞机必须存活
            - 画布必须有效
        """
        try:
            if self.is_alive:
                bullet_x = self.x + self.width / 2
                bullet_y = self.y
                bullet = Bullet(self.canvas, bullet_x, bullet_y, is_player=True)
                self.bullets.append(bullet)
                logger.debug(f"发射子弹，位置: ({bullet_x}, {bullet_y})")
                return bullet
        except Exception as e:
            logger.error(f"发射子弹失败: {e}")
        return None
    
    def get_bounding_box(self) -> Tuple[float, float, float, float]:
        """
        获取碰撞检测边界框
        
        返回:
            Tuple[float, float, float, float]: (x1, y1, x2, y2) 左上角和右下角坐标
        """
        return (
            self.x - 10,
            self.y,
            self.x + self.width + 10,
            self.y + self.height
        )
    
    def destroy(self) -> None:
        """
        销毁玩家飞机
        
        异常处理:
            捕获画布操作异常，确保即使销毁失败也能正确设置状态
        """
        try:
            self.is_alive = False
            if self.shape:
                self.canvas.delete(self.shape)
            if self.cockpit:
                self.canvas.delete(self.cockpit)
            if self.left_wing:
                self.canvas.delete(self.left_wing)
            if self.right_wing:
                self.canvas.delete(self.right_wing)
            logger.info("玩家飞机已销毁")
        except tk.TclError as e:
            logger.warning(f"销毁飞机时画布错误（可能已被销毁）: {e}")
        except Exception as e:
            logger.error(f"销毁飞机失败: {e}")


class EnemyPlane:
    """
    敌机类
    
    属性:
        canvas: 画布对象
        enemy_type: 敌机类型 ('normal', 'fast', 'big')
        x, y: 当前坐标
        width, height: 尺寸
        speed: 移动速度
        color: 颜色
        points: 击毁得分
        is_alive: 是否存活
    """
    
    def __init__(self, canvas: tk.Canvas, x: float, y: float, enemy_type: str = 'normal'):
        """
        初始化敌机
        
        参数:
            canvas: 画布对象
            x: 初始X坐标
            y: 初始Y坐标
            enemy_type: 敌机类型 ('normal', 'fast', 'big')
        
        敌机类型说明:
            - normal: 普通敌机，速度中等，得分 10
            - fast: 快速敌机，速度快，得分 20
            - big: 大型敌机，速度慢，得分 50
        """
        try:
            validate_canvas(canvas, "canvas")
            validate_position(x, y, param_name="敌机坐标")
            validate_enemy_type(enemy_type)
            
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
            
            self.shape: int = self.canvas.create_polygon(
                self.x + self.width / 2, self.y + self.height,
                self.x, self.y,
                self.x + self.width, self.y,
                fill=self.color, outline='white'
            )
            
            self.cockpit: int = self.canvas.create_oval(
                self.x + self.width / 2 - 6, self.y + self.height * 0.3,
                self.x + self.width / 2 + 6, self.y + self.height * 0.5,
                fill='yellow', outline='white'
            )
            
            logger.debug(f"创建敌机，类型: {enemy_type}, 位置: ({x}, {y})")
            
        except (CanvasError, InvalidPositionError, InvalidTypeError, InvalidArgumentError) as e:
            logger.error(f"参数验证失败: {e}")
            raise
        except Exception as e:
            logger.error(f"敌机初始化失败: {e}")
            raise GameException(f"敌机初始化失败: {e}") from e
    
    def move(self) -> None:
        """
        敌机向下移动
        
        边界检查:
            当敌机移出画布下边界时自动销毁
        """
        try:
            self.y += self.speed
            self._update_position()
            
            canvas_height = self.canvas.winfo_height()
            if self.y > canvas_height:
                self.is_alive = False
                self.destroy()
        except Exception as e:
            logger.error(f"敌机移动失败: {e}")
    
    def _update_position(self) -> None:
        """
        更新敌机在画布上的位置
        """
        try:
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
        except tk.TclError as e:
            logger.warning(f"更新敌机位置时画布错误: {e}")
        except Exception as e:
            logger.error(f"更新敌机位置失败: {e}")
    
    def get_bounding_box(self) -> Tuple[float, float, float, float]:
        """
        获取碰撞检测边界框
        
        返回:
            Tuple[float, float, float, float]: (x1, y1, x2, y2) 左上角和右下角坐标
        """
        return (
            self.x,
            self.y,
            self.x + self.width,
            self.y + self.height
        )
    
    def destroy(self) -> None:
        """
        销毁敌机
        """
        try:
            self.is_alive = False
            if self.shape:
                self.canvas.delete(self.shape)
            if self.cockpit:
                self.canvas.delete(self.cockpit)
            logger.debug(f"敌机已销毁，类型: {self.enemy_type}")
        except tk.TclError as e:
            logger.warning(f"销毁敌机时画布错误: {e}")
        except Exception as e:
            logger.error(f"销毁敌机失败: {e}")


class Bullet:
    """
    子弹类
    
    属性:
        canvas: 画布对象
        x, y: 当前坐标
        is_player: 是否为玩家子弹
        speed: 移动速度
        width, height: 尺寸
        is_alive: 是否存活
    """
    
    def __init__(self, canvas: tk.Canvas, x: float, y: float, is_player: bool = True):
        """
        初始化子弹
        
        参数:
            canvas: 画布对象
            x: 初始X坐标
            y: 初始Y坐标
            is_player: 是否为玩家子弹（True为玩家，False为敌机）
        """
        try:
            validate_canvas(canvas, "canvas")
            validate_position(x, y, param_name="子弹坐标")
            
            if not isinstance(is_player, bool):
                raise InvalidArgumentError(
                    f"is_player 必须是布尔类型，实际类型: {type(is_player).__name__}"
                )
            
            self.canvas = canvas
            self.x = x
            self.y = y
            self.is_player = is_player
            self.speed = 10 if is_player else 5
            self.width = 6
            self.height = 15
            self.is_alive = True
            
            color = 'yellow' if is_player else 'green'
            self.shape: int = self.canvas.create_rectangle(
                self.x - self.width / 2, self.y,
                self.x + self.width / 2, self.y + self.height,
                fill=color, outline='white'
            )
            
        except (CanvasError, InvalidPositionError, InvalidArgumentError) as e:
            logger.error(f"参数验证失败: {e}")
            raise
        except Exception as e:
            logger.error(f"子弹初始化失败: {e}")
            raise GameException(f"子弹初始化失败: {e}") from e
    
    def move(self) -> None:
        """
        子弹移动（玩家子弹向上，敌机子弹向下）
        
        边界检查:
            当子弹移出画布时自动销毁
        """
        try:
            if self.is_player:
                self.y -= self.speed
            else:
                self.y += self.speed
            
            self._update_position()
            
            canvas_height = self.canvas.winfo_height()
            if self.y < -self.height or self.y > canvas_height:
                self.is_alive = False
                self.destroy()
        except Exception as e:
            logger.error(f"子弹移动失败: {e}")
    
    def _update_position(self) -> None:
        """
        更新子弹在画布上的位置
        """
        try:
            self.canvas.coords(
                self.shape,
                self.x - self.width / 2, self.y,
                self.x + self.width / 2, self.y + self.height
            )
        except tk.TclError as e:
            logger.warning(f"更新子弹位置时画布错误: {e}")
        except Exception as e:
            logger.error(f"更新子弹位置失败: {e}")
    
    def get_bounding_box(self) -> Tuple[float, float, float, float]:
        """
        获取碰撞检测边界框
        
        返回:
            Tuple[float, float, float, float]: (x1, y1, x2, y2) 左上角和右下角坐标
        """
        return (
            self.x - self.width / 2,
            self.y,
            self.x + self.width / 2,
            self.y + self.height
        )
    
    def destroy(self) -> None:
        """
        销毁子弹
        """
        try:
            self.is_alive = False
            if self.shape:
                self.canvas.delete(self.shape)
        except tk.TclError as e:
            logger.warning(f"销毁子弹时画布错误: {e}")
        except Exception as e:
            logger.error(f"销毁子弹失败: {e}")


class Explosion:
    """
    爆炸效果类
    
    属性:
        canvas: 画布对象
        x, y: 爆炸中心坐标
        frame: 当前动画帧
        max_frames: 最大帧数
        is_alive: 是否存活
    """
    
    def __init__(self, canvas: tk.Canvas, x: float, y: float):
        """
        初始化爆炸效果
        
        参数:
            canvas: 画布对象
            x: 爆炸中心X坐标
            y: 爆炸中心Y坐标
        """
        try:
            import math
            
            validate_canvas(canvas, "canvas")
            validate_position(x, y, param_name="爆炸效果坐标")
            
            self.canvas = canvas
            self.x = x
            self.y = y
            self.frame = 0
            self.max_frames = 10
            self.is_alive = True
            
            self.shapes: List[int] = []
            self._create_explosion()
            
            logger.debug(f"创建爆炸效果，位置: ({x}, {y})")
            
        except (CanvasError, InvalidPositionError, InvalidArgumentError) as e:
            logger.error(f"参数验证失败: {e}")
            raise
        except Exception as e:
            logger.error(f"爆炸效果初始化失败: {e}")
    
    def _create_explosion(self) -> None:
        """
        创建爆炸效果图形
        
        实现:
            - 创建8个方向的火焰粒子
            - 创建中心火球
        """
        try:
            import math
            
            colors = ['yellow', 'orange', 'red', 'white']
            for i in range(8):
                angle = i * 45
                rad = math.radians(angle)
                dx = math.cos(rad) * 20
                dy = math.sin(rad) * 20
                shape = self.canvas.create_oval(
                    self.x + dx - 5, self.y + dy - 5,
                    self.x + dx + 5, self.y + dy + 5,
                    fill=colors[i % len(colors)], outline=''
                )
                self.shapes.append(shape)
            
            self.center: int = self.canvas.create_oval(
                self.x - 15, self.y - 15,
                self.x + 15, self.y + 15,
                fill='yellow', outline='orange'
            )
        except Exception as e:
            logger.error(f"创建爆炸图形失败: {e}")
    
    def update(self) -> None:
        """
        更新爆炸动画帧
        
        实现:
            - 帧计数器递增
            - 达到最大帧数后销毁
        """
        try:
            self.frame += 1
            if self.frame >= self.max_frames:
                self.destroy()
        except Exception as e:
            logger.error(f"更新爆炸动画失败: {e}")
    
    def destroy(self) -> None:
        """
        销毁爆炸效果
        """
        try:
            self.is_alive = False
            for shape in self.shapes:
                self.canvas.delete(shape)
            if hasattr(self, 'center'):
                self.canvas.delete(self.center)
        except tk.TclError as e:
            logger.warning(f"销毁爆炸效果时画布错误: {e}")
        except Exception as e:
            logger.error(f"销毁爆炸效果失败: {e}")


class Game:
    """
    游戏主类
    
    负责管理游戏的所有核心功能：
    - 游戏初始化和主循环
    - 用户输入处理
    - 游戏状态管理
    - 碰撞检测
    - UI显示
    """
    
    def __init__(self):
        """
        初始化游戏
        
        异常处理:
            捕获初始化过程中的所有异常，确保游戏能够优雅退出
        """
        try:
            logger.info("初始化游戏...")
            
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
            
            self.player: Optional[PlayerPlane] = None
            self.enemies: List[EnemyPlane] = []
            self.bullets: List[Bullet] = []
            self.explosions: List[Explosion] = []
            
            self.enemy_spawn_timer = 0
            self.enemy_spawn_interval = 60
            
            self.shoot_cooldown = 0
            self.shoot_delay = 10
            
            self.keys_pressed: set = set()
            
            self._setup_global_exception_handler()
            
            self._create_ui()
            self._bind_events()
            self._init_game()
            
            logger.info("游戏初始化完成")
            
        except Exception as e:
            logger.critical(f"游戏初始化失败: {e}")
            logger.critical(traceback.format_exc())
            self._show_error_dialog("初始化失败", f"游戏初始化失败:\n{e}")
            raise
    
    def _setup_global_exception_handler(self) -> None:
        """
        设置全局异常处理器
        
        作用:
            捕获未处理的异常，记录日志并显示错误对话框
        """
        def handle_exception(exc_type, exc_value, exc_traceback):
            if issubclass(exc_type, KeyboardInterrupt):
                sys.__excepthook__(exc_type, exc_value, exc_traceback)
                return
            
            logger.critical("未处理的异常:", exc_info=(exc_type, exc_value, exc_traceback))
            
            error_msg = ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))
            self._show_error_dialog("程序错误", f"发生未处理的异常:\n{error_msg}")
        
        sys.excepthook = handle_exception
    
    def _show_error_dialog(self, title: str, message: str) -> None:
        """
        显示错误对话框
        
        参数:
            title: 对话框标题
            message: 错误消息
        """
        try:
            messagebox.showerror(title, message)
        except Exception as e:
            logger.error(f"显示错误对话框失败: {e}")
    
    def _create_ui(self) -> None:
        """
        创建游戏UI元素
        
        包括:
            - 分数显示
            - 游戏结束文本
        """
        try:
            self.score_text: int = self.canvas.create_text(
                10, 10,
                text=f"得分: {self.score}",
                fill='white',
                font=('Arial', 16, 'bold'),
                anchor='nw'
            )
            
            self.game_over_text: Optional[int] = None
            self.restart_button = None
            
        except Exception as e:
            logger.error(f"创建UI失败: {e}")
            raise GameException(f"创建UI失败: {e}") from e
    
    def _bind_events(self) -> None:
        """
        绑定键盘事件
        
        绑定的事件:
            - <KeyPress>: 按键按下
            - <KeyRelease>: 按键释放
        """
        try:
            self.root.bind('<KeyPress>', self._on_key_press)
            self.root.bind('<KeyRelease>', self._on_key_release)
        except Exception as e:
            logger.error(f"绑定事件失败: {e}")
    
    def _on_key_press(self, event: tk.Event) -> None:
        """
        按键按下事件处理
        
        参数:
            event: tkinter 事件对象
        
        支持的按键:
            - P/p: 暂停/继续
            - R/r: 重新开始（游戏结束时）
            - 方向键/WASD: 移动
            - 空格: 射击
        """
        try:
            self.keys_pressed.add(event.keysym)
            
            if event.keysym == 'p' or event.keysym == 'P':
                self._toggle_pause()
            elif event.keysym == 'r' or event.keysym == 'R':
                if self.game_over:
                    self._restart_game()
        except Exception as e:
            logger.error(f"处理按键按下事件失败: {e}")
    
    def _on_key_release(self, event: tk.Event) -> None:
        """
        按键释放事件处理
        
        参数:
            event: tkinter 事件对象
        """
        try:
            if event.keysym in self.keys_pressed:
                self.keys_pressed.remove(event.keysym)
        except Exception as e:
            logger.error(f"处理按键释放事件失败: {e}")
    
    def _toggle_pause(self) -> None:
        """
        切换暂停状态
        
        功能:
            - 暂停时显示暂停文本
            - 继续时隐藏暂停文本
        """
        try:
            if not self.game_over:
                self.is_paused = not self.is_paused
                if self.is_paused:
                    logger.info("游戏暂停")
                    self.pause_text: int = self.canvas.create_text(
                        self.screen_width / 2, self.screen_height / 2,
                        text="游戏暂停\n按 P 继续",
                        fill='yellow',
                        font=('Arial', 24, 'bold'),
                        justify='center'
                    )
                else:
                    logger.info("游戏继续")
                    if hasattr(self, 'pause_text'):
                        self.canvas.delete(self.pause_text)
        except Exception as e:
            logger.error(f"切换暂停状态失败: {e}")
    
    def _init_game(self) -> None:
        """
        初始化游戏状态
        
        功能:
            - 重置分数和游戏状态
            - 清空所有游戏对象
            - 创建新的玩家飞机
            - 重置单例实例
        """
        try:
            logger.info("初始化游戏状态...")
            
            self.score = 0
            self.game_over = False
            self.is_paused = False
            self.enemies = []
            self.bullets = []
            self.explosions = []
            self.enemy_spawn_timer = 0
            self.shoot_cooldown = 0
            
            PlayerPlane.reset_instance()
            
            self.player = PlayerPlane(
                self.canvas,
                self.screen_width / 2 - 25,
                self.screen_height - 100
            )
            
            self._update_score_display()
            
            if self.game_over_text:
                self.canvas.delete(self.game_over_text)
                self.game_over_text = None
            
            logger.info("游戏状态初始化完成")
            
        except Exception as e:
            logger.error(f"初始化游戏状态失败: {e}")
            raise GameException(f"初始化游戏状态失败: {e}") from e
    
    def _spawn_enemy(self) -> None:
        """
        生成敌机
        
        生成规则:
            - 定时生成（由 enemy_spawn_interval 控制）
            - 随机类型: 10% 大型, 20% 快速, 70% 普通
            - 随机X位置
        """
        try:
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
                
        except Exception as e:
            logger.error(f"生成敌机失败: {e}")
    
    def _update_player(self) -> None:
        """
        更新玩家飞机状态
        
        功能:
            - 处理移动输入
            - 处理射击输入
            - 射击冷却控制
        """
        try:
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
                    
        except Exception as e:
            logger.error(f"更新玩家状态失败: {e}")
    
    def _update_enemies(self) -> None:
        """
        更新敌机状态
        
        功能:
            - 移动所有存活的敌机
            - 移除已销毁的敌机
        """
        try:
            for enemy in self.enemies[:]:
                if enemy.is_alive:
                    enemy.move()
                else:
                    self.enemies.remove(enemy)
        except Exception as e:
            logger.error(f"更新敌机状态失败: {e}")
    
    def _update_bullets(self) -> None:
        """
        更新子弹状态
        
        功能:
            - 移动所有存活的子弹
            - 移除已销毁的子弹
        """
        try:
            for bullet in self.bullets[:]:
                if bullet.is_alive:
                    bullet.move()
                else:
                    self.bullets.remove(bullet)
        except Exception as e:
            logger.error(f"更新子弹状态失败: {e}")
    
    def _update_explosions(self) -> None:
        """
        更新爆炸效果
        
        功能:
            - 更新所有存活的爆炸动画
            - 移除已结束的爆炸效果
        """
        try:
            for explosion in self.explosions[:]:
                if explosion.is_alive:
                    explosion.update()
                else:
                    self.explosions.remove(explosion)
        except Exception as e:
            logger.error(f"更新爆炸效果失败: {e}")
    
    def _check_collisions(self) -> None:
        """
        碰撞检测
        
        检测类型:
            1. 玩家飞机与敌机碰撞 -> 游戏结束
            2. 玩家子弹与敌机碰撞 -> 敌机销毁，加分
        """
        try:
            if not self.player or not self.player.is_alive:
                return
            
            player_box = self.player.get_bounding_box()
            
            for enemy in self.enemies[:]:
                if not enemy.is_alive:
                    continue
                
                enemy_box = enemy.get_bounding_box()
                
                if self._is_colliding(player_box, enemy_box):
                    logger.info("玩家与敌机碰撞！")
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
                        logger.debug(f"子弹击中敌机，类型: {enemy.enemy_type}, 得分: {enemy.points}")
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
                        
        except Exception as e:
            logger.error(f"碰撞检测失败: {e}")
    
    def _is_colliding(self, box1: Tuple[float, float, float, float], 
                       box2: Tuple[float, float, float, float]) -> bool:
        """
        检测两个矩形是否碰撞（AABB 轴对齐矩形碰撞检测）
        
        参数:
            box1: 第一个矩形 (x1, y1, x2, y2)
            box2: 第二个矩形 (x1, y1, x2, y2)
        
        返回:
            bool: True表示碰撞，False表示未碰撞
        
        算法说明:
            AABB 碰撞检测通过检查两个矩形在 x 轴和 y 轴上是否都有重叠来判断。
            如果任一轴上没有重叠，则两个矩形不碰撞。
        """
        try:
            x1_1, y1_1, x2_1, y2_1 = box1
            x1_2, y1_2, x2_2, y2_2 = box2
            
            return not (x2_1 < x1_2 or x1_1 > x2_2 or y2_1 < y1_2 or y1_1 > y2_2)
        except Exception as e:
            logger.error(f"碰撞检测计算失败: {e}")
            return False
    
    def _create_explosion(self, x: float, y: float) -> None:
        """
        创建爆炸效果
        
        参数:
            x: 爆炸中心X坐标
            y: 爆炸中心Y坐标
        """
        try:
            explosion = Explosion(self.canvas, x, y)
            self.explosions.append(explosion)
        except Exception as e:
            logger.error(f"创建爆炸效果失败: {e}")
    
    def _update_score_display(self) -> None:
        """
        更新分数显示
        """
        try:
            self.canvas.itemconfig(self.score_text, text=f"得分: {self.score}")
        except Exception as e:
            logger.error(f"更新分数显示失败: {e}")
    
    def _game_over(self) -> None:
        """
        游戏结束
        
        功能:
            - 设置游戏结束状态
            - 显示游戏结束文本
            - 记录最终得分
        """
        try:
            self.game_over = True
            logger.info(f"游戏结束，最终得分: {self.score}")
            
            self.game_over_text = self.canvas.create_text(
                self.screen_width / 2, self.screen_height / 2 - 50,
                text=f"游戏结束!\n最终得分: {self.score}\n\n按 R 重新开始",
                fill='red',
                font=('Arial', 24, 'bold'),
                justify='center'
            )
        except Exception as e:
            logger.error(f"游戏结束处理失败: {e}")
    
    def _restart_game(self) -> None:
        """
        重新开始游戏
        
        功能:
            - 清空画布
            - 重置单例实例
            - 重新初始化游戏
        """
        try:
            logger.info("重新开始游戏...")
            self.canvas.delete('all')
            PlayerPlane.reset_instance()
            self._create_ui()
            self._init_game()
        except Exception as e:
            logger.error(f"重新开始游戏失败: {e}")
            self._show_error_dialog("重新开始失败", f"重新开始游戏失败:\n{e}")
    
    def _game_loop(self) -> None:
        """
        游戏主循环
        
        循环内容:
            1. 生成敌机
            2. 更新玩家状态
            3. 更新敌机状态
            4. 更新子弹状态
            5. 更新爆炸效果
            6. 碰撞检测
        
        帧率控制:
            使用 after(16) 实现约 60 FPS 的帧率
        """
        try:
            if not self.game_over and not self.is_paused:
                self._spawn_enemy()
                self._update_player()
                self._update_enemies()
                self._update_bullets()
                self._update_explosions()
                self._check_collisions()
        except Exception as e:
            logger.error(f"游戏主循环异常: {e}")
        finally:
            self.root.after(16, self._game_loop)
    
    def start(self) -> None:
        """
        启动游戏
        
        功能:
            - 启动游戏主循环
            - 进入 tkinter 主事件循环
        """
        try:
            logger.info("启动游戏...")
            self._game_loop()
            self.root.mainloop()
        except Exception as e:
            logger.critical(f"游戏启动失败: {e}")
            raise


def main() -> None:
    """
    主函数
    
    功能:
        - 创建游戏实例
        - 启动游戏
        - 异常处理
    """
    try:
        logger.info("=" * 50)
        logger.info("经典飞机大战游戏启动")
        logger.info("=" * 50)
        logger.info(f"Python 版本: {sys.version}")
        logger.info(f"操作系统: {sys.platform}")
        
        game = Game()
        game.start()
        
    except KeyboardInterrupt:
        logger.info("用户中断游戏")
    except Exception as e:
        logger.critical(f"游戏运行时错误: {e}")
        logger.critical(traceback.format_exc())
        sys.exit(1)
    finally:
        logger.info("游戏退出")


if __name__ == '__main__':
    main()
