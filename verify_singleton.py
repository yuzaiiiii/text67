#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单例模式修复验证脚本
用于验证 __init__ 只被调用一次
"""

import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import threading
import time


class MockCanvas:
    """模拟画布类"""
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
    
    def coords(self, *args, **kwargs):
        pass
    
    def delete(self, *args, **kwargs):
        pass
    
    def itemconfig(self, *args, **kwargs):
        pass


print("=" * 70)
print("单例模式修复验证测试")
print("=" * 70)
print(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
print()

from plane_game import PlayerPlane, SingletonMeta

print("\n" + "-" * 70)
print("测试 1: 验证 __init__ 只被调用一次")
print("-" * 70)

SingletonMeta.reset(PlayerPlane)

mock_canvas = MockCanvas()

init_call_count = 0
original_init = PlayerPlane.__init__

def tracked_init(self, canvas, x, y):
    global init_call_count
    init_call_count += 1
    print(f"  [DEBUG] __init__ 被调用第 {init_call_count} 次，参数: x={x}, y={y}")
    original_init(self, canvas, x, y)

PlayerPlane.__init__ = tracked_init

print("\n  第一次实例化: PlayerPlane(mock_canvas, 100, 100)")
p1 = PlayerPlane(mock_canvas, 100, 100)
print(f"  p1 ID: {id(p1)}")
print(f"  p1.x: {p1.x}, p1.y: {p1.y}")

print("\n  第二次实例化: PlayerPlane(mock_canvas, 200, 200)")
p2 = PlayerPlane(mock_canvas, 200, 200)
print(f"  p2 ID: {id(p2)}")
print(f"  p2.x: {p2.x}, p2.y: {p2.y}")

print("\n  第三次实例化: PlayerPlane(mock_canvas, 300, 300)")
p3 = PlayerPlane(mock_canvas, 300, 300)
print(f"  p3 ID: {id(p3)}")
print(f"  p3.x: {p3.x}, p3.y: {p3.y}")

print()
print(f"  __init__ 调用次数: {init_call_count}")
print(f"  p1 is p2: {p1 is p2}")
print(f"  p1 is p3: {p1 is p3}")
print(f"  p2 is p3: {p2 is p3}")

assert init_call_count == 1, f"__init__ 应该只被调用 1 次，但实际调用了 {init_call_count} 次"
assert p1 is p2, "p1 和 p2 应该是同一个实例"
assert p1 is p3, "p1 和 p3 应该是同一个实例"

print("\n  [PASS] 测试 1 通过: __init__ 只被调用一次！")

print("\n" + "-" * 70)
print("测试 2: 验证实例属性未被重复初始化覆盖")
print("-" * 70)

print(f"\n  p1.x = {p1.x} (应该是 100，不是 200 或 300)")
print(f"  p1.y = {p1.y} (应该是 100，不是 200 或 300)")

assert p1.x == 100, f"p1.x 应该是 100，但实际是 {p1.x}"
assert p1.y == 100, f"p1.y 应该是 100，但实际是 {p1.y}"

print("\n  [PASS] 测试 2 通过: 实例属性保持第一次初始化的值！")

print("\n" + "-" * 70)
print("测试 3: 验证 reset_instance 后可以创建新实例")
print("-" * 70)

print("\n  重置单例实例...")
SingletonMeta.reset(PlayerPlane)

print("\n  第四次实例化: PlayerPlane(mock_canvas, 400, 400)")
p4 = PlayerPlane(mock_canvas, 400, 400)
print(f"  p4 ID: {id(p4)}")
print(f"  p4.x: {p4.x}, p4.y: {p4.y}")

print()
print(f"  p4 is p1: {p4 is p1}")
print(f"  __init__ 总调用次数: {init_call_count}")

assert p4 is not p1, "重置后应该创建新实例"
assert p4.x == 400, f"p4.x 应该是 400，但实际是 {p4.x}"
assert init_call_count == 2, f"__init__ 应该被调用 2 次，但实际调用了 {init_call_count} 次"

print("\n  [PASS] 测试 3 通过: 重置后可以创建新实例！")

print("\n" + "-" * 70)
print("测试 4: 多线程环境下的单例安全性")
print("-" * 70)

SingletonMeta.reset(PlayerPlane)
init_call_count = 0

instances = []
errors = []
lock = threading.Lock()

def create_instance():
    global init_call_count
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

print(f"\n  启动 {thread_count} 个线程同时实例化...")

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
    sys.exit(1)

print(f"  收集到 {len(instances)} 个实例引用")

first_instance = instances[0]
all_same = all(inst is first_instance for inst in instances)
unique_ids = set(id(inst) for inst in instances)

print(f"  唯一实例ID数量: {len(unique_ids)}")
print(f"  所有实例相同: {all_same}")
print(f"  __init__ 调用次数: {init_call_count}")

assert len(unique_ids) == 1, f"单例模式线程不安全！发现 {len(unique_ids)} 个不同实例"
assert all_same, "所有线程应该获取同一个实例"
assert init_call_count == 1, f"__init__ 应该只被调用 1 次，但实际调用了 {init_call_count} 次"

print("\n  [PASS] 测试 4 通过: 多线程环境下单例模式安全！")

print("\n" + "=" * 70)
print("所有测试通过！")
print("=" * 70)
print()
print("修复效果总结:")
print("  1. __init__ 只被调用一次 ✓")
print("  2. 实例属性不会被重复初始化覆盖 ✓")
print("  3. reset_instance 后可以创建新实例 ✓")
print("  4. 多线程环境下安全 ✓")
print()
print("旧实现问题:")
print("  - 每次调用 PlayerPlane(...) 时，__init__ 都会被调用")
print("  - 只是通过 _initialized 标志提前返回，不是根本解决")
print()
print("新实现（元类方案）:")
print("  - 元类的 __call__ 方法完全控制实例化流程")
print("  - 实例已存在时，直接返回已有实例")
print("  - __new__ 和 __init__ 都不会被调用！")
print()
