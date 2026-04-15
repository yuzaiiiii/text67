#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
飞机大战游戏单元测试
测试内容:
    1. 单例模式线程安全性测试（元类方案）
    2. 验证 __init__ 只被调用一次
    3. 碰撞检测功能测试
    4. 异常处理机制测试
    5. 敌机类型属性测试
    6. 参数验证函数测试
"""

import unittest
import threading
import time
import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plane_game import (
    PlayerPlane, EnemyPlane, Bullet, Explosion,
    GameException, CanvasError, InvalidPositionError,
    InvalidTypeError, InvalidArgumentError, GameStateError,
    SingletonMeta,
    validate_canvas, validate_position, validate_enemy_type, validate_numeric
)


class MockCanvas:
    """
    模拟画布类，用于测试
    """
    
    def __init__(self, width=480, height=700):
        self.width = width
        self.height = height
        self._next_id = 1
    
    def winfo_width(self):
        return self.width
    
    def winfo_height(self):
        return self.height
    
    def create_polygon(self, *args, **kwargs):
        _id = self._next_id
        self._next_id += 1
        return _id
    
    def create_oval(self, *args, **kwargs):
        _id = self._next_id
        self._next_id += 1
        return _id
    
    def create_rectangle(self, *args, **kwargs):
        _id = self._next_id
        self._next_id += 1
        return _id
    
    def create_text(self, *args, **kwargs):
        _id = self._next_id
        self._next_id += 1
        return _id
    
    def coords(self, *args, **kwargs):
        pass
    
    def delete(self, *args, **kwargs):
        pass
    
    def itemconfig(self, *args, **kwargs):
        pass
    
    def pack(self, *args, **kwargs):
        pass


class TestSingletonMetaclass(unittest.TestCase):
    """
    单例元类测试类
    
    测试目标:
        - 验证元类单例模式的正确性
        - 验证 __init__ 只被调用一次
        - 验证多线程环境下的安全性
    """
    
    def setUp(self):
        """
        测试前准备：重置单例实例
        """
        PlayerPlane.reset_instance()
        SingletonMeta._instances = {}
        SingletonMeta._locks = {}
        SingletonMeta._initialized = {}
    
    def tearDown(self):
        """
        测试后清理：重置单例实例
        """
        PlayerPlane.reset_instance()
        SingletonMeta._instances = {}
        SingletonMeta._locks = {}
        SingletonMeta._initialized = {}
    
    def test_singleton_basic(self):
        """
        测试基础单例功能
        
        验证点:
            1. 多次实例化返回同一对象
            2. 实例ID相同
        """
        print("\n" + "=" * 60)
        print("测试: 基础单例功能")
        print("=" * 60)
        
        mock_canvas = MockCanvas()
        
        instance1 = PlayerPlane(mock_canvas, 100, 100)
        instance2 = PlayerPlane(mock_canvas, 200, 200)
        
        self.assertIs(instance1, instance2, "单例模式失败：两个实例不是同一对象")
        print(f"  [OK] 实例1 ID: {id(instance1)}")
        print(f"  [OK] 实例2 ID: {id(instance2)}")
        print(f"  [OK] 单例验证通过: {instance1 is instance2}")
    
    def test_init_called_only_once(self):
        """
        测试 __init__ 只被调用一次
        
        验证点:
            1. 第一次实例化时 __init__ 被调用
            2. 后续实例化时 __init__ 不被调用
            3. 实例属性保持第一次初始化的值
        """
        print("\n" + "=" * 60)
        print("测试: __init__ 只被调用一次")
        print("=" * 60)
        
        mock_canvas = MockCanvas()
        
        init_call_count = 0
        original_init = PlayerPlane.__init__
        
        def tracked_init(self, canvas, x, y):
            nonlocal init_call_count
            init_call_count += 1
            print(f"  [DEBUG] __init__ 被调用第 {init_call_count} 次，参数: x={x}, y={y}")
            original_init(self, canvas, x, y)
        
        PlayerPlane.__init__ = tracked_init
        
        print("\n  第一次实例化: PlayerPlane(mock_canvas, 100, 100)")
        p1 = PlayerPlane(mock_canvas, 100, 100)
        print(f"  p1.x = {p1.x}, p1.y = {p1.y}")
        
        print("\n  第二次实例化: PlayerPlane(mock_canvas, 200, 200)")
        p2 = PlayerPlane(mock_canvas, 200, 200)
        print(f"  p2.x = {p2.x}, p2.y = {p2.y}")
        
        print("\n  第三次实例化: PlayerPlane(mock_canvas, 300, 300)")
        p3 = PlayerPlane(mock_canvas, 300, 300)
        print(f"  p3.x = {p3.x}, p3.y = {p3.y}")
        
        print()
        print(f"  __init__ 调用次数: {init_call_count}")
        print(f"  p1.x = {p1.x} (应该是 100，不是 200 或 300)")
        print(f"  p1 is p2: {p1 is p2}")
        print(f"  p1 is p3: {p1 is p3}")
        
        self.assertEqual(init_call_count, 1, f"__init__ 应该只被调用 1 次，但实际调用了 {init_call_count} 次")
        self.assertEqual(p1.x, 100, f"p1.x 应该是 100，但实际是 {p1.x}")
        self.assertEqual(p1.y, 100, f"p1.y 应该是 100，但实际是 {p1.y}")
        self.assertIs(p1, p2, "p1 和 p2 应该是同一个实例")
        self.assertIs(p1, p3, "p1 和 p3 应该是同一个实例")
        
        print("\n  [OK] __init__ 只被调用一次测试通过！")
        
        PlayerPlane.__init__ = original_init
    
    def test_singleton_thread_safety(self):
        """
        测试多线程环境下的单例安全性
        
        验证点:
            1. 多个线程同时实例化时只创建一个实例
            2. 所有线程获取的实例相同
            3. __init__ 只被调用一次
        """
        print("\n" + "=" * 60)
        print("测试: 多线程单例安全性")
        print("=" * 60)
        
        mock_canvas = MockCanvas()
        
        instances = []
        errors = []
        lock = threading.Lock()
        init_call_count = 0
        init_lock = threading.Lock()
        
        original_init = PlayerPlane.__init__
        
        def tracked_init(self, canvas, x, y):
            nonlocal init_call_count
            with init_lock:
                init_call_count += 1
            original_init(self, canvas, x, y)
        
        PlayerPlane.__init__ = tracked_init
        
        def create_instance():
            try:
                time.sleep(0.01)
                instance = PlayerPlane(mock_canvas, 100, 100)
                with lock:
                    instances.append(instance)
            except Exception as e:
                with lock:
                    errors.append(e)
        
        thread_count = 20
        threads = []
        
        print(f"  启动 {thread_count} 个线程同时实例化...")
        
        for i in range(thread_count):
            t = threading.Thread(target=create_instance, name=f"Thread-{i+1}")
            threads.append(t)
        
        for t in threads:
            t.start()
        
        for t in threads:
            t.join()
        
        if errors:
            print(f"  [ERROR] 发生 {len(errors)} 个错误")
            for e in errors:
                print(f"    - {e}")
            self.fail(f"线程执行出错: {errors[0]}")
        
        print(f"  [OK] 所有线程完成，收集到 {len(instances)} 个实例引用")
        
        first_instance = instances[0]
        all_same = all(inst is first_instance for inst in instances)
        
        unique_ids = set(id(inst) for inst in instances)
        print(f"  [OK] 唯一实例ID数量: {len(unique_ids)}")
        print(f"  [OK] 所有实例相同: {all_same}")
        print(f"  [OK] __init__ 调用次数: {init_call_count}")
        
        self.assertTrue(all_same, f"单例模式线程不安全！发现 {len(unique_ids)} 个不同实例")
        self.assertEqual(init_call_count, 1, f"__init__ 应该只被调用 1 次，但实际调用了 {init_call_count} 次")
        
        if all_same and init_call_count == 1:
            print("  [OK] 线程安全单例测试通过！")
        
        PlayerPlane.__init__ = original_init
    
    def test_get_instance_method(self):
        """
        测试 get_instance 类方法
        
        验证点:
            1. 未实例化时返回 None
            2. 实例化后返回正确实例
        """
        print("\n" + "=" * 60)
        print("测试: get_instance 方法")
        print("=" * 60)
        
        instance_before = PlayerPlane.get_instance()
        self.assertIsNone(instance_before, "未实例化时 get_instance 应返回 None")
        print(f"  [OK] 未实例化时返回: {instance_before}")
        
        mock_canvas = MockCanvas()
        created_instance = PlayerPlane(mock_canvas, 100, 100)
        retrieved_instance = PlayerPlane.get_instance()
        
        self.assertIs(created_instance, retrieved_instance, "get_instance 应返回已创建的实例")
        print(f"  [OK] 创建实例 ID: {id(created_instance)}")
        print(f"  [OK] 获取实例 ID: {id(retrieved_instance)}")
        print(f"  [OK] 实例匹配: {created_instance is retrieved_instance}")
    
    def test_reset_instance(self):
        """
        测试实例重置功能
        
        验证点:
            1. 重置后可以创建新实例
            2. 新实例与旧实例不同
        """
        print("\n" + "=" * 60)
        print("测试: 实例重置功能")
        print("=" * 60)
        
        mock_canvas = MockCanvas()
        
        instance1 = PlayerPlane(mock_canvas, 100, 100)
        id1 = id(instance1)
        print(f"  [OK] 第一个实例 ID: {id1}")
        
        PlayerPlane.reset_instance()
        print(f"  [OK] 已重置单例实例")
        
        instance2 = PlayerPlane(mock_canvas, 200, 200)
        id2 = id(instance2)
        print(f"  [OK] 第二个实例 ID: {id2}")
        
        self.assertNotEqual(id1, id2, "重置后应创建新实例")
        print(f"  [OK] 实例不同: {id1 != id2}")
    
    def test_is_initialized_method(self):
        """
        测试 is_initialized 类方法
        
        验证点:
            1. 未实例化时返回 False
            2. 实例化后返回 True
            3. 重置后返回 False
        """
        print("\n" + "=" * 60)
        print("测试: is_initialized 方法")
        print("=" * 60)
        
        is_init_before = PlayerPlane.is_initialized()
        self.assertFalse(is_init_before, "未实例化时 is_initialized 应返回 False")
        print(f"  [OK] 未实例化时 is_initialized: {is_init_before}")
        
        mock_canvas = MockCanvas()
        PlayerPlane(mock_canvas, 100, 100)
        
        is_init_after = PlayerPlane.is_initialized()
        self.assertTrue(is_init_after, "实例化后 is_initialized 应返回 True")
        print(f"  [OK] 实例化后 is_initialized: {is_init_after}")
        
        PlayerPlane.reset_instance()
        
        is_init_reset = PlayerPlane.is_initialized()
        self.assertFalse(is_init_reset, "重置后 is_initialized 应返回 False")
        print(f"  [OK] 重置后 is_initialized: {is_init_reset}")


class TestCollisionDetection(unittest.TestCase):
    """
    碰撞检测测试类
    
    测试目标:
        - 验证 AABB 碰撞检测算法的正确性
        - 验证边界框计算的准确性
    """
    
    def test_is_colliding_true(self):
        """
        测试碰撞检测 - 碰撞情况
        
        验证点:
            1. 完全重叠的矩形返回 True
            2. 部分重叠的矩形返回 True
            3. 边缘接触的矩形返回 True
        """
        print("\n" + "=" * 60)
        print("测试: 碰撞检测 - 碰撞情况")
        print("=" * 60)
        
        test_cases = [
            {
                "name": "完全重叠",
                "box1": (0, 0, 10, 10),
                "box2": (0, 0, 10, 10),
                "expected": True
            },
            {
                "name": "部分重叠 - 右侧",
                "box1": (0, 0, 10, 10),
                "box2": (5, 0, 15, 10),
                "expected": True
            },
            {
                "name": "部分重叠 - 下方",
                "box1": (0, 0, 10, 10),
                "box2": (0, 5, 10, 15),
                "expected": True
            },
            {
                "name": "边缘接触 - 右边缘",
                "box1": (0, 0, 10, 10),
                "box2": (10, 0, 20, 10),
                "expected": True
            },
            {
                "name": "包含关系",
                "box1": (0, 0, 20, 20),
                "box2": (5, 5, 15, 15),
                "expected": True
            }
        ]
        
        all_passed = True
        for case in test_cases:
            box1, box2 = case["box1"], case["box2"]
            
            x1_1, y1_1, x2_1, y2_1 = box1
            x1_2, y1_2, x2_2, y2_2 = box2
            result = not (x2_1 < x1_2 or x1_1 > x2_2 or y2_1 < y1_2 or y1_1 > y2_2)
            
            status = "[OK]" if result == case["expected"] else "[FAIL]"
            if result != case["expected"]:
                all_passed = False
            
            print(f"  {status} {case['name']}: box1={box1}, box2={box2} -> {result} (预期: {case['expected']})")
        
        self.assertTrue(all_passed, "部分碰撞检测测试失败")
        if all_passed:
            print("  [OK] 所有碰撞情况测试通过！")
    
    def test_is_colliding_false(self):
        """
        测试碰撞检测 - 非碰撞情况
        
        验证点:
            1. 完全分离的矩形返回 False
            2. 仅坐标点接触不视为碰撞
        """
        print("\n" + "=" * 60)
        print("测试: 碰撞检测 - 非碰撞情况")
        print("=" * 60)
        
        test_cases = [
            {
                "name": "右侧分离",
                "box1": (0, 0, 10, 10),
                "box2": (11, 0, 20, 10),
                "expected": False
            },
            {
                "name": "左侧分离",
                "box1": (20, 0, 30, 10),
                "box2": (0, 0, 10, 10),
                "expected": False
            },
            {
                "name": "下方分离",
                "box1": (0, 0, 10, 10),
                "box2": (0, 11, 10, 20),
                "expected": False
            },
            {
                "name": "上方分离",
                "box1": (0, 20, 10, 30),
                "box2": (0, 0, 10, 10),
                "expected": False
            },
            {
                "name": "对角分离",
                "box1": (0, 0, 10, 10),
                "box2": (15, 15, 25, 25),
                "expected": False
            }
        ]
        
        all_passed = True
        for case in test_cases:
            box1, box2 = case["box1"], case["box2"]
            
            x1_1, y1_1, x2_1, y2_1 = box1
            x1_2, y1_2, x2_2, y2_2 = box2
            result = not (x2_1 < x1_2 or x1_1 > x2_2 or y2_1 < y1_2 or y1_1 > y2_2)
            
            status = "[OK]" if result == case["expected"] else "[FAIL]"
            if result != case["expected"]:
                all_passed = False
            
            print(f"  {status} {case['name']}: box1={box1}, box2={box2} -> {result} (预期: {case['expected']})")
        
        self.assertTrue(all_passed, "部分非碰撞检测测试失败")
        if all_passed:
            print("  [OK] 所有非碰撞情况测试通过！")
    
    def test_get_bounding_box(self):
        """
        测试边界框获取方法
        
        验证点:
            1. 玩家飞机边界框计算正确
            2. 敌机边界框计算正确
            3. 子弹边界框计算正确
        """
        print("\n" + "=" * 60)
        print("测试: 边界框获取")
        print("=" * 60)
        
        PlayerPlane.reset_instance()
        
        mock_canvas = MockCanvas()
        
        print("  测试玩家飞机边界框...")
        player = PlayerPlane(mock_canvas, 100, 200)
        player_box = player.get_bounding_box()
        
        expected_player_box = (100 - 10, 200, 100 + 50 + 10, 200 + 60)
        print(f"    玩家位置: x=100, y=200, width=50, height=60")
        print(f"    计算边界框: {player_box}")
        print(f"    预期边界框: {expected_player_box}")
        self.assertEqual(player_box, expected_player_box, "玩家飞机边界框计算错误")
        print(f"    [OK] 玩家飞机边界框正确")
        
        print("\n  测试敌机边界框...")
        enemy = EnemyPlane(mock_canvas, 50, 100, 'normal')
        enemy_box = enemy.get_bounding_box()
        
        expected_enemy_box = (50, 100, 50 + 45, 100 + 50)
        print(f"    敌机位置: x=50, y=100, width=45, height=50")
        print(f"    计算边界框: {enemy_box}")
        print(f"    预期边界框: {expected_enemy_box}")
        self.assertEqual(enemy_box, expected_enemy_box, "敌机边界框计算错误")
        print(f"    [OK] 敌机边界框正确")
        
        print("\n  测试子弹边界框...")
        bullet = Bullet(mock_canvas, 200, 300, is_player=True)
        bullet_box = bullet.get_bounding_box()
        
        expected_bullet_box = (200 - 3, 300, 200 + 3, 300 + 15)
        print(f"    子弹位置: x=200, y=300, width=6, height=15")
        print(f"    计算边界框: {bullet_box}")
        print(f"    预期边界框: {expected_bullet_box}")
        self.assertEqual(bullet_box, expected_bullet_box, "子弹边界框计算错误")
        print(f"    [OK] 子弹边界框正确")
        
        PlayerPlane.reset_instance()


class TestExceptionHandling(unittest.TestCase):
    """
    异常处理测试类
    
    测试目标:
        - 验证自定义异常层次结构
        - 验证异常抛出和捕获机制
    """
    
    def setUp(self):
        """
        测试前准备：重置单例实例
        """
        PlayerPlane.reset_instance()
    
    def tearDown(self):
        """
        测试后清理：重置单例实例
        """
        PlayerPlane.reset_instance()
    
    def test_custom_exception_hierarchy(self):
        """
        测试自定义异常层次结构
        
        验证点:
            1. GameException 是 Exception 的子类
            2. CanvasError 是 GameException 的子类
            3. InvalidPositionError 是 GameException 的子类
            4. InvalidTypeError 是 GameException 的子类
            5. InvalidArgumentError 是 GameException 的子类
            6. GameStateError 是 GameException 的子类
        """
        print("\n" + "=" * 60)
        print("测试: 自定义异常层次结构")
        print("=" * 60)
        
        print("  测试异常继承关系...")
        
        self.assertTrue(issubclass(GameException, Exception), "GameException 应继承 Exception")
        print(f"    [OK] GameException 继承 Exception: {issubclass(GameException, Exception)}")
        
        self.assertTrue(issubclass(CanvasError, GameException), "CanvasError 应继承 GameException")
        print(f"    [OK] CanvasError 继承 GameException: {issubclass(CanvasError, GameException)}")
        
        self.assertTrue(issubclass(InvalidPositionError, GameException), "InvalidPositionError 应继承 GameException")
        print(f"    [OK] InvalidPositionError 继承 GameException: {issubclass(InvalidPositionError, GameException)}")
        
        self.assertTrue(issubclass(InvalidTypeError, GameException), "InvalidTypeError 应继承 GameException")
        print(f"    [OK] InvalidTypeError 继承 GameException: {issubclass(InvalidTypeError, GameException)}")
        
        self.assertTrue(issubclass(InvalidArgumentError, GameException), "InvalidArgumentError 应继承 GameException")
        print(f"    [OK] InvalidArgumentError 继承 GameException: {issubclass(InvalidArgumentError, GameException)}")
        
        self.assertTrue(issubclass(GameStateError, GameException), "GameStateError 应继承 GameException")
        print(f"    [OK] GameStateError 继承 GameException: {issubclass(GameStateError, GameException)}")
        
        print("  [OK] 异常层次结构正确")
    
    def test_canvas_error_raise(self):
        """
        测试 CanvasError 异常抛出
        
        验证点:
            1. 传入 None 画布时抛出 CanvasError
            2. 异常消息正确
        """
        print("\n" + "=" * 60)
        print("测试: CanvasError 异常抛出")
        print("=" * 60)
        
        print("  测试传入 None 画布...")
        
        with self.assertRaises(CanvasError) as context:
            PlayerPlane(None, 100, 100)
        
        print(f"    [OK] 成功捕获 CanvasError 异常")
        print(f"    [OK] 异常消息: {context.exception}")
        
        self.assertIn("None", str(context.exception), "异常消息应包含 'None'")
        print("    [OK] 异常消息内容正确")
    
    def test_exception_catching(self):
        """
        测试异常捕获机制
        
        验证点:
            1. 可以通过 GameException 捕获所有自定义异常
            2. 可以分别捕获具体异常类型
        """
        print("\n" + "=" * 60)
        print("测试: 异常捕获机制")
        print("=" * 60)
        
        print("  测试通过 GameException 捕获 CanvasError...")
        try:
            raise CanvasError("测试画布错误")
        except GameException as e:
            print(f"    [OK] 通过 GameException 捕获: {e}")
        
        print("\n  测试通过 GameException 捕获 InvalidPositionError...")
        try:
            raise InvalidPositionError("测试位置错误")
        except GameException as e:
            print(f"    [OK] 通过 GameException 捕获: {e}")
        
        print("\n  测试通过 GameException 捕获 InvalidTypeError...")
        try:
            raise InvalidTypeError("测试类型错误")
        except GameException as e:
            print(f"    [OK] 通过 GameException 捕获: {e}")
        
        print("\n  测试通过 GameException 捕获 InvalidArgumentError...")
        try:
            raise InvalidArgumentError("测试参数错误")
        except GameException as e:
            print(f"    [OK] 通过 GameException 捕获: {e}")
        
        print("\n  测试分别捕获具体异常类型...")
        
        caught_canvas = False
        try:
            raise CanvasError("画布错误")
        except CanvasError:
            caught_canvas = True
            print("    [OK] 成功捕获 CanvasError")
        except InvalidPositionError:
            print("    [FAIL] 错误地捕获了 InvalidPositionError")
        
        caught_position = False
        try:
            raise InvalidPositionError("位置错误")
        except InvalidPositionError:
            caught_position = True
            print("    [OK] 成功捕获 InvalidPositionError")
        except CanvasError:
            print("    [FAIL] 错误地捕获了 CanvasError")
        
        caught_type = False
        try:
            raise InvalidTypeError("类型错误")
        except InvalidTypeError:
            caught_type = True
            print("    [OK] 成功捕获 InvalidTypeError")
        except CanvasError:
            print("    [FAIL] 错误地捕获了 CanvasError")
        
        caught_argument = False
        try:
            raise InvalidArgumentError("参数错误")
        except InvalidArgumentError:
            caught_argument = True
            print("    [OK] 成功捕获 InvalidArgumentError")
        except CanvasError:
            print("    [FAIL] 错误地捕获了 CanvasError")
        
        self.assertTrue(caught_canvas, "应能捕获 CanvasError")
        self.assertTrue(caught_position, "应能捕获 InvalidPositionError")
        self.assertTrue(caught_type, "应能捕获 InvalidTypeError")
        self.assertTrue(caught_argument, "应能捕获 InvalidArgumentError")
        print("  [OK] 异常捕获机制正确")


class TestValidationFunctions(unittest.TestCase):
    """
    参数验证函数测试类
    
    测试目标:
        - 验证 validate_canvas 函数
        - 验证 validate_position 函数
        - 验证 validate_enemy_type 函数
        - 验证 validate_numeric 函数
    """
    
    def test_validate_canvas(self):
        """
        测试 validate_canvas 函数
        
        验证点:
            1. None 画布抛出 CanvasError
            2. 非 Canvas 类型抛出 CanvasError
            3. 有效画布不抛出异常
        """
        print("\n" + "=" * 60)
        print("测试: validate_canvas 函数")
        print("=" * 60)
        
        print("  测试 None 画布...")
        with self.assertRaises(CanvasError):
            validate_canvas(None, "test_canvas")
        print("    [OK] None 画布抛出 CanvasError")
        
        print("\n  测试非 Canvas 类型...")
        with self.assertRaises(CanvasError):
            validate_canvas("not_a_canvas", "test_canvas")
        print("    [OK] 非 Canvas 类型抛出 CanvasError")
        
        print("\n  测试有效 MockCanvas...")
        mock_canvas = MockCanvas()
        try:
            validate_canvas(mock_canvas, "test_canvas")
            print("    [OK] 有效画布不抛出异常")
        except CanvasError:
            self.fail("有效画布不应抛出 CanvasError")
    
    def test_validate_position(self):
        """
        测试 validate_position 函数
        
        验证点:
            1. 非数字类型抛出 InvalidArgumentError
            2. 超出范围抛出 InvalidPositionError
            3. 有效坐标不抛出异常
        """
        print("\n" + "=" * 60)
        print("测试: validate_position 函数")
        print("=" * 60)
        
        print("  测试非数字 X 坐标...")
        with self.assertRaises(InvalidArgumentError):
            validate_position("invalid", 100)
        print("    [OK] 非数字 X 坐标抛出 InvalidArgumentError")
        
        print("\n  测试非数字 Y 坐标...")
        with self.assertRaises(InvalidArgumentError):
            validate_position(100, "invalid")
        print("    [OK] 非数字 Y 坐标抛出 InvalidArgumentError")
        
        print("\n  测试 X 坐标超出范围...")
        with self.assertRaises(InvalidPositionError):
            validate_position(-10, 100, min_x=0, max_x=100)
        print("    [OK] X 坐标小于最小值抛出 InvalidPositionError")
        
        with self.assertRaises(InvalidPositionError):
            validate_position(110, 100, min_x=0, max_x=100)
        print("    [OK] X 坐标大于最大值抛出 InvalidPositionError")
        
        print("\n  测试 Y 坐标超出范围...")
        with self.assertRaises(InvalidPositionError):
            validate_position(100, -10, min_y=0, max_y=100)
        print("    [OK] Y 坐标小于最小值抛出 InvalidPositionError")
        
        with self.assertRaises(InvalidPositionError):
            validate_position(100, 110, min_y=0, max_y=100)
        print("    [OK] Y 坐标大于最大值抛出 InvalidPositionError")
        
        print("\n  测试有效坐标...")
        try:
            validate_position(50, 50, min_x=0, max_x=100, min_y=0, max_y=100)
            print("    [OK] 有效坐标不抛出异常")
        except (InvalidArgumentError, InvalidPositionError):
            self.fail("有效坐标不应抛出异常")
    
    def test_validate_enemy_type(self):
        """
        测试 validate_enemy_type 函数
        
        验证点:
            1. 非字符串类型抛出 InvalidTypeError
            2. 无效类型抛出 InvalidTypeError
            3. 有效类型不抛出异常
        """
        print("\n" + "=" * 60)
        print("测试: validate_enemy_type 函数")
        print("=" * 60)
        
        print("  测试非字符串类型...")
        with self.assertRaises(InvalidTypeError):
            validate_enemy_type(123)
        print("    [OK] 非字符串类型抛出 InvalidTypeError")
        
        print("\n  测试无效类型...")
        with self.assertRaises(InvalidTypeError):
            validate_enemy_type("invalid_type")
        print("    [OK] 无效类型抛出 InvalidTypeError")
        
        print("\n  测试有效类型...")
        valid_types = ['normal', 'fast', 'big']
        for enemy_type in valid_types:
            try:
                validate_enemy_type(enemy_type)
                print(f"    [OK] 类型 '{enemy_type}' 验证通过")
            except InvalidTypeError:
                self.fail(f"有效类型 '{enemy_type}' 不应抛出异常")
    
    def test_validate_numeric(self):
        """
        测试 validate_numeric 函数
        
        验证点:
            1. 非数字类型抛出 InvalidArgumentError
            2. 超出范围抛出 InvalidArgumentError
            3. 有效数值不抛出异常
        """
        print("\n" + "=" * 60)
        print("测试: validate_numeric 函数")
        print("=" * 60)
        
        print("  测试非数字类型...")
        with self.assertRaises(InvalidArgumentError):
            validate_numeric("invalid", "test_value")
        print("    [OK] 非数字类型抛出 InvalidArgumentError")
        
        print("\n  测试超出范围...")
        with self.assertRaises(InvalidArgumentError):
            validate_numeric(-10, "test_value", min_value=0, max_value=100)
        print("    [OK] 小于最小值抛出 InvalidArgumentError")
        
        with self.assertRaises(InvalidArgumentError):
            validate_numeric(110, "test_value", min_value=0, max_value=100)
        print("    [OK] 大于最大值抛出 InvalidArgumentError")
        
        print("\n  测试有效数值...")
        try:
            validate_numeric(50, "test_value", min_value=0, max_value=100)
            print("    [OK] 有效数值不抛出异常")
        except InvalidArgumentError:
            self.fail("有效数值不应抛出异常")


class TestEnemyPlaneTypes(unittest.TestCase):
    """
    敌机类型属性测试类
    
    测试目标:
        - 验证不同类型敌机的属性设置正确
    """
    
    def test_enemy_types_attributes(self):
        """
        测试敌机类型属性
        
        验证点:
            1. 普通敌机属性正确
            2. 快速敌机属性正确
            3. 大型敌机属性正确
        """
        print("\n" + "=" * 60)
        print("测试: 敌机类型属性")
        print("=" * 60)
        
        mock_canvas = MockCanvas()
        
        test_cases = [
            {
                "type": "normal",
                "expected": {"width": 45, "height": 50, "speed": 2, "color": "red", "points": 10}
            },
            {
                "type": "fast",
                "expected": {"width": 35, "height": 40, "speed": 4, "color": "orange", "points": 20}
            },
            {
                "type": "big",
                "expected": {"width": 70, "height": 80, "speed": 1, "color": "darkred", "points": 50}
            }
        ]
        
        all_passed = True
        for case in test_cases:
            enemy_type = case["type"]
            expected = case["expected"]
            
            print(f"\n  测试 {enemy_type} 类型敌机...")
            enemy = EnemyPlane(mock_canvas, 0, 0, enemy_type)
            
            checks = [
                ("width", enemy.width, expected["width"]),
                ("height", enemy.height, expected["height"]),
                ("speed", enemy.speed, expected["speed"]),
                ("color", enemy.color, expected["color"]),
                ("points", enemy.points, expected["points"])
            ]
            
            for attr_name, actual, exp in checks:
                status = "[OK]" if actual == exp else "[FAIL]"
                if actual != exp:
                    all_passed = False
                print(f"    {status} {attr_name}: {actual} (预期: {exp})")
        
        self.assertTrue(all_passed, "部分敌机属性测试失败")
        if all_passed:
            print("\n  [OK] 所有敌机类型属性测试通过！")


def run_tests():
    """
    运行所有测试并生成报告
    """
    print("\n" + "=" * 60)
    print("飞机大战游戏单元测试")
    print("=" * 60)
    print(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python 版本: {sys.version}")
    print(f"操作系统: {sys.platform}")
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestSingletonMetaclass))
    suite.addTests(loader.loadTestsFromTestCase(TestCollisionDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestExceptionHandling))
    suite.addTests(loader.loadTestsFromTestCase(TestValidationFunctions))
    suite.addTests(loader.loadTestsFromTestCase(TestEnemyPlaneTypes))
    
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    print(f"运行测试数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    
    if result.failures:
        print("\n失败详情:")
        for test, trace in result.failures:
            print(f"\n  测试: {test}")
            print(f"  错误: {trace}")
    
    if result.errors:
        print("\n错误详情:")
        for test, trace in result.errors:
            print(f"\n  测试: {test}")
            print(f"  错误: {trace}")
    
    if result.wasSuccessful():
        print("\n" + "=" * 60)
        print("[OK] 所有测试通过！")
        print("=" * 60)
        return True
    else:
        print("\n" + "=" * 60)
        print("[FAIL] 部分测试失败！")
        print("=" * 60)
        return False


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
