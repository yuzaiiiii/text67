# -*- coding: utf-8 -*-
"""
经典贪吃蛇游戏 - 优化版
功能特性：
- 图形化菜单界面
- 可视化难度选择
- 精美的蛇和食物造型
- 完善的暂停和确认对话框
- 平滑动画和渐变效果
"""

import pygame
import random
import sys
import math

pygame.init()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 155, 0)
LIGHT_GREEN = (0, 255, 100)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
PINK = (255, 192, 203)
CYAN = (0, 255, 255)
GOLD = (255, 215, 0)
BROWN = (139, 69, 19)

BLOCK_SIZE = 30
WIDTH = 900
HEIGHT = 700
GRID_WIDTH = WIDTH // BLOCK_SIZE
GRID_HEIGHT = HEIGHT // BLOCK_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('贪吃蛇游戏 - 优化版')

clock = pygame.time.Clock()

try:
    font_title = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 48)
    font_large = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 36)
    font_medium = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 28)
    font_small = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 20)
except:
    font_title = pygame.font.SysFont('microsoftyaheimicrosoftyaheiui', 48)
    font_large = pygame.font.SysFont('microsoftyaheimicrosoftyaheiui', 36)
    font_medium = pygame.font.SysFont('microsoftyaheimicrosoftyaheiui', 28)
    font_small = pygame.font.SysFont('microsoftyaheimicrosoftyaheiui', 20)

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.hovered = False
        self.border_radius = 15

    def draw(self, surface):
        current_color = self.hover_color if self.hovered else self.color
        
        pygame.draw.rect(surface, current_color, self.rect, border_radius=self.border_radius)
        
        border_color = LIGHT_GRAY if self.hovered else GRAY
        pygame.draw.rect(surface, border_color, self.rect, 3, border_radius=self.border_radius)
        
        if self.hovered:
            shadow_rect = self.rect.copy()
            shadow_rect.y += 3
            pygame.draw.rect(surface, (0, 0, 0, 50), shadow_rect, border_radius=self.border_radius)
            surface.blit(surface, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        
        text_surf = font_medium.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def check_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        return self.hovered

    def is_clicked(self, mouse_pos, mouse_clicked):
        if self.rect.collidepoint(mouse_pos) and mouse_clicked:
            return True
        return False

class Particle:
    def __init__(self, x, y, color, lifespan=30):
        self.x = x
        self.y = y
        self.color = color
        self.lifespan = lifespan
        self.max_lifespan = lifespan
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.size = random.randint(3, 8)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifespan -= 1
        self.vx *= 0.95
        self.vy *= 0.95

    def draw(self, surface):
        alpha = int(255 * (self.lifespan / self.max_lifespan))
        temp_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        
        color_with_alpha = (*self.color[:3], alpha)
        pygame.draw.circle(temp_surface, color_with_alpha, 
                          (self.size, self.size), self.size)
        
        surface.blit(temp_surface, (int(self.x - self.size), int(self.y - self.size)))

    def is_dead(self):
        return self.lifespan <= 0

class Snake:
    def __init__(self):
        start_x = (GRID_WIDTH // 2) * BLOCK_SIZE
        start_y = (GRID_HEIGHT // 2) * BLOCK_SIZE
        self.body = [
            (start_x, start_y),
            (start_x - BLOCK_SIZE, start_y),
            (start_x - BLOCK_SIZE * 2, start_y)
        ]
        self.direction = (BLOCK_SIZE, 0)
        self.next_direction = (BLOCK_SIZE, 0)
        self.grow = False
        self.animation_frame = 0
        self.head_angle = 0

    def move(self):
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)

        if self.grow:
            self.body = [new_head] + self.body
            self.grow = False
        else:
            self.body = [new_head] + self.body[:-1]
        
        self.animation_frame = (self.animation_frame + 1) % 60

    def change_direction(self, new_dir):
        dir_x, dir_y = self.direction
        new_dir_x, new_dir_y = new_dir

        if (new_dir_x != -dir_x) or (new_dir_y != -dir_y):
            self.next_direction = new_dir

    def get_head(self):
        return self.body[0]

    def check_collision(self):
        head = self.get_head()

        if head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT:
            return True

        if head in self.body[1:]:
            return True

        return False

    def draw(self, surface):
        body_length = len(self.body)
        
        for i in range(body_length - 1, -1, -1):
            block = self.body[i]
            
            if i == 0:
                self._draw_head(surface, block)
            elif i == body_length - 1:
                self._draw_tail(surface, block, i)
            else:
                self._draw_body_segment(surface, block, i, body_length)

    def _draw_head(self, surface, block):
        x, y = block
        
        head_color = GREEN
        if self.direction == (BLOCK_SIZE, 0):
            self.head_angle = 0
        elif self.direction == (-BLOCK_SIZE, 0):
            self.head_angle = 180
        elif self.direction == (0, -BLOCK_SIZE):
            self.head_angle = 270
        else:
            self.head_angle = 90
        
        head_rect = pygame.Rect(x + 2, y + 2, BLOCK_SIZE - 4, BLOCK_SIZE - 4)
        pygame.draw.rect(surface, head_color, head_rect, border_radius=8)
        
        inner_rect = pygame.Rect(x + 5, y + 5, BLOCK_SIZE - 10, BLOCK_SIZE - 10)
        pygame.draw.rect(surface, LIGHT_GREEN, inner_rect, border_radius=5)
        
        eye_offset = self.animation_frame % 20
        eye_blink = eye_offset < 2
        
        if self.direction == (BLOCK_SIZE, 0):
            eye1_x = x + BLOCK_SIZE * 0.7
            eye1_y = y + BLOCK_SIZE * 0.3
            eye2_x = x + BLOCK_SIZE * 0.7
            eye2_y = y + BLOCK_SIZE * 0.7
        elif self.direction == (-BLOCK_SIZE, 0):
            eye1_x = x + BLOCK_SIZE * 0.3
            eye1_y = y + BLOCK_SIZE * 0.3
            eye2_x = x + BLOCK_SIZE * 0.3
            eye2_y = y + BLOCK_SIZE * 0.7
        elif self.direction == (0, -BLOCK_SIZE):
            eye1_x = x + BLOCK_SIZE * 0.3
            eye1_y = y + BLOCK_SIZE * 0.3
            eye2_x = x + BLOCK_SIZE * 0.7
            eye2_y = y + BLOCK_SIZE * 0.3
        else:
            eye1_x = x + BLOCK_SIZE * 0.3
            eye1_y = y + BLOCK_SIZE * 0.7
            eye2_x = x + BLOCK_SIZE * 0.7
            eye2_y = y + BLOCK_SIZE * 0.7
        
        if not eye_blink:
            pygame.draw.circle(surface, WHITE, (int(eye1_x), int(eye1_y)), 5)
            pygame.draw.circle(surface, WHITE, (int(eye2_x), int(eye2_y)), 5)
            pygame.draw.circle(surface, BLACK, (int(eye1_x + 1), int(eye1_y)), 3)
            pygame.draw.circle(surface, BLACK, (int(eye2_x + 1), int(eye2_y)), 3)
        else:
            pygame.draw.line(surface, BLACK, 
                           (int(eye1_x - 4), int(eye1_y)), 
                           (int(eye1_x + 4), int(eye1_y)), 2)
            pygame.draw.line(surface, BLACK, 
                           (int(eye2_x - 4), int(eye2_y)), 
                           (int(eye2_x + 4), int(eye2_y)), 2)

    def _draw_body_segment(self, surface, block, index, total_length):
        x, y = block
        
        progress = index / total_length
        r = int(GREEN[0] * (0.7 + progress * 0.3))
        g = int(GREEN[1] * (0.7 + progress * 0.3))
        b = int(GREEN[2] * (0.7 + progress * 0.3))
        segment_color = (min(r, 255), min(g, 255), min(b, 255))
        
        body_rect = pygame.Rect(x + 3, y + 3, BLOCK_SIZE - 6, BLOCK_SIZE - 6)
        pygame.draw.rect(surface, segment_color, body_rect, border_radius=6)
        
        inner_rect = pygame.Rect(x + 6, y + 6, BLOCK_SIZE - 12, BLOCK_SIZE - 12)
        pygame.draw.rect(surface, (100, 220, 100), inner_rect, border_radius=4)
        
        pattern_rect = pygame.Rect(x + 10, y + 10, BLOCK_SIZE - 20, BLOCK_SIZE - 20)
        pygame.draw.rect(surface, (50, 180, 50), pattern_rect, border_radius=3)

    def _draw_tail(self, surface, block, index):
        x, y = block
        
        prev_block = self.body[index - 1] if len(self.body) > 1 else block
        dx = prev_block[0] - x
        dy = prev_block[1] - y
        
        tail_rect = pygame.Rect(x + 4, y + 4, BLOCK_SIZE - 8, BLOCK_SIZE - 8)
        pygame.draw.rect(surface, DARK_GREEN, tail_rect, border_radius=5)
        
        tip_x = x + BLOCK_SIZE // 2 + dx // 4
        tip_y = y + BLOCK_SIZE // 2 + dy // 4
        pygame.draw.circle(surface, (0, 100, 0), (int(tip_x), int(tip_y)), 4)

class Food:
    def __init__(self, snake_body=None):
        if snake_body:
            self.position = self.generate_position(snake_body)
        else:
            self.position = self.generate_position()
        self.animation_frame = 0
        self.pulse_size = 0
        self.food_type = random.choice(['normal', 'golden', 'special'])
        
        if self.food_type == 'golden':
            self.color = GOLD
            self.points = 30
        elif self.food_type == 'special':
            self.color = PURPLE
            self.points = 20
        else:
            self.color = RED
            self.points = 10

    def generate_position(self, snake_body=[]):
        while True:
            grid_x = random.randint(1, GRID_WIDTH - 2)
            grid_y = random.randint(1, GRID_HEIGHT - 2)
            x = grid_x * BLOCK_SIZE
            y = grid_y * BLOCK_SIZE

            if (x, y) not in snake_body:
                return (x, y)

    def regenerate(self, snake_body):
        self.position = self.generate_position(snake_body)
        self.animation_frame = 0
        self.food_type = random.choices(
            ['normal', 'golden', 'special'],
            weights=[70, 10, 20],
            k=1
        )[0]
        
        if self.food_type == 'golden':
            self.color = GOLD
            self.points = 30
        elif self.food_type == 'special':
            self.color = PURPLE
            self.points = 20
        else:
            self.color = RED
            self.points = 10

    def update(self):
        self.animation_frame += 1
        self.pulse_size = abs(math.sin(self.animation_frame * 0.1)) * 3

    def draw(self, surface):
        x, y = self.position
        center_x = x + BLOCK_SIZE // 2
        center_y = y + BLOCK_SIZE // 2
        
        self._draw_shadow(surface, center_x, center_y)
        
        if self.food_type == 'golden':
            self._draw_apple(surface, x, y, GOLD, YELLOW)
        elif self.food_type == 'special':
            self._draw_star(surface, center_x, center_y, PURPLE, PINK)
        else:
            self._draw_apple(surface, x, y, RED, ORANGE)
        
        self._draw_glow(surface, center_x, center_y)

    def _draw_shadow(self, surface, center_x, center_y):
        shadow_surface = pygame.Surface((BLOCK_SIZE, BLOCK_SIZE), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surface, (0, 0, 0, 30), 
                          (0, BLOCK_SIZE // 2, BLOCK_SIZE, BLOCK_SIZE // 2))
        surface.blit(shadow_surface, 
                    (int(center_x - BLOCK_SIZE // 2), int(center_y - BLOCK_SIZE // 2 + 5)))

    def _draw_apple(self, surface, x, y, main_color, highlight_color):
        pulse = int(self.pulse_size)
        
        apple_rect = pygame.Rect(x + 4 - pulse//2, y + 6 - pulse//2, 
                                 BLOCK_SIZE - 8 + pulse, BLOCK_SIZE - 10 + pulse)
        pygame.draw.ellipse(surface, main_color, apple_rect)
        
        highlight_rect = pygame.Rect(x + 8, y + 10, 6, 8)
        pygame.draw.ellipse(surface, highlight_color, highlight_rect)
        
        stem_rect = pygame.Rect(x + BLOCK_SIZE // 2 - 2, y + 2, 4, 8)
        pygame.draw.rect(surface, BROWN, stem_rect)
        
        leaf_points = [
            (x + BLOCK_SIZE // 2 + 2, y + 6),
            (x + BLOCK_SIZE // 2 + 10, y + 2),
            (x + BLOCK_SIZE // 2 + 8, y + 10),
        ]
        pygame.draw.polygon(surface, (34, 139, 34), leaf_points)

    def _draw_star(self, surface, center_x, center_y, main_color, highlight_color):
        pulse = int(self.pulse_size)
        size = (BLOCK_SIZE // 2 - 2) + pulse
        points = []
        
        for i in range(5):
            angle = (i * 72 - 90) * math.pi / 180
            outer_x = center_x + size * math.cos(angle)
            outer_y = center_y + size * math.sin(angle)
            points.append((int(outer_x), int(outer_y)))
            
            inner_angle = ((i * 72 + 36) - 90) * math.pi / 180
            inner_x = center_x + (size // 2) * math.cos(inner_angle)
            inner_y = center_y + (size // 2) * math.sin(inner_angle)
            points.append((int(inner_x), int(inner_y)))
        
        pygame.draw.polygon(surface, main_color, points)
        
        pygame.draw.circle(surface, highlight_color, (center_x, center_y), 4)

    def _draw_glow(self, surface, center_x, center_y):
        glow_surface = pygame.Surface((BLOCK_SIZE + 10, BLOCK_SIZE + 10), pygame.SRCALPHA)
        alpha = int(50 + self.pulse_size * 5)
        pygame.draw.circle(glow_surface, (*self.color[:3], alpha), 
                          (BLOCK_SIZE // 2 + 5, BLOCK_SIZE // 2 + 5), BLOCK_SIZE // 2 + 3)
        surface.blit(glow_surface, (int(center_x - BLOCK_SIZE // 2 - 5), 
                                    int(center_y - BLOCK_SIZE // 2 - 5)))

def draw_text(text, font, color, x, y, surface, center=True):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_surface, text_rect)
    return text_rect

def draw_gradient_background(surface, start_color, end_color):
    height = surface.get_height()
    width = surface.get_width()
    
    for y in range(height):
        r = int(start_color[0] + (end_color[0] - start_color[0]) * (y / height))
        g = int(start_color[1] + (end_color[1] - start_color[1]) * (y / height))
        b = int(start_color[2] + (end_color[2] - start_color[2]) * (y / height))
        pygame.draw.line(surface, (r, g, b), (0, y), (width, y))

def draw_grid(surface, alpha=30):
    grid_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    
    for x in range(0, WIDTH, BLOCK_SIZE):
        pygame.draw.line(grid_surface, (255, 255, 255, alpha), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, BLOCK_SIZE):
        pygame.draw.line(grid_surface, (255, 255, 255, alpha), (0, y), (WIDTH, y))
    
    surface.blit(grid_surface, (0, 0))

class ConfirmDialog:
    def __init__(self, title, message, yes_text="确定", no_text="取消"):
        self.title = title
        self.message = message
        self.yes_text = yes_text
        self.no_text = no_text
        self.result = None
        self.visible = False
        
        dialog_width = 400
        dialog_height = 200
        self.dialog_rect = pygame.Rect(
            (WIDTH - dialog_width) // 2,
            (HEIGHT - dialog_height) // 2,
            dialog_width, dialog_height
        )
        
        button_width = 120
        button_height = 50
        button_spacing = 40
        
        self.yes_button = Button(
            self.dialog_rect.centerx - button_width - button_spacing // 2,
            self.dialog_rect.bottom - 80,
            button_width, button_height,
            yes_text, GREEN, LIGHT_GREEN
        )
        
        self.no_button = Button(
            self.dialog_rect.centerx + button_spacing // 2,
            self.dialog_rect.bottom - 80,
            button_width, button_height,
            no_text, RED, (255, 100, 100)
        )

    def show(self):
        self.visible = True
        self.result = None

    def hide(self):
        self.visible = False

    def handle_event(self, event, mouse_pos):
        if not self.visible:
            return None
        
        if event.type == pygame.MOUSEMOTION:
            self.yes_button.check_hover(mouse_pos)
            self.no_button.check_hover(mouse_pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.yes_button.is_clicked(mouse_pos, True):
                self.result = True
                self.hide()
                return True
            if self.no_button.is_clicked(mouse_pos, True):
                self.result = False
                self.hide()
                return False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.result = True
                self.hide()
                return True
            if event.key == pygame.K_ESCAPE:
                self.result = False
                self.hide()
                return False
        
        return None

    def draw(self, surface):
        if not self.visible:
            return
        
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        
        pygame.draw.rect(surface, DARK_GRAY, self.dialog_rect, border_radius=15)
        pygame.draw.rect(surface, GRAY, self.dialog_rect, 3, border_radius=15)
        
        inner_rect = self.dialog_rect.copy()
        inner_rect.inflate_ip(-10, -10)
        pygame.draw.rect(surface, (50, 50, 50), inner_rect, border_radius=12)
        
        draw_text(self.title, font_large, YELLOW, 
                 self.dialog_rect.centerx, self.dialog_rect.y + 35, surface)
        
        lines = self.message.split('\n')
        for i, line in enumerate(lines):
            draw_text(line, font_small, WHITE,
                     self.dialog_rect.centerx, self.dialog_rect.y + 80 + i * 25, surface)
        
        self.yes_button.draw(surface)
        self.no_button.draw(surface)

def draw_hud(surface, score, high_score, level, speed, game_time):
    hud_surface = pygame.Surface((WIDTH, 60))
    hud_surface.fill((30, 30, 30))
    hud_surface.set_alpha(230)
    surface.blit(hud_surface, (0, 0))
    
    pygame.draw.line(surface, GRAY, (0, 60), (WIDTH, 60), 2)
    
    score_text = font_medium.render(f"得分: {score}", True, GREEN)
    high_score_text = font_small.render(f"最高: {high_score}", True, GOLD)
    surface.blit(score_text, (20, 15))
    surface.blit(high_score_text, (20, 42))
    
    level_colors = [GREEN, YELLOW, ORANGE, RED]
    level_names = ["初级", "中级", "高级", "专家级"]
    level_text = font_medium.render(f"难度: {level_names[level-1]}", True, level_colors[level-1])
    surface.blit(level_text, (WIDTH // 2 - 80, 15))
    
    minutes = int(game_time // 60)
    seconds = int(game_time % 60)
    time_text = font_small.render(f"时间: {minutes:02d}:{seconds:02d}", True, CYAN)
    surface.blit(time_text, (WIDTH // 2 - 40, 42))
    
    speed_text = font_medium.render(f"速度: {level}级", True, PINK)
    help_text = font_small.render("P暂停 | R重开 | ESC退出", True, LIGHT_GRAY)
    surface.blit(speed_text, (WIDTH - 150, 15))
    surface.blit(help_text, (WIDTH - 220, 42))

def show_start_screen(surface, particles, high_score):
    draw_gradient_background(surface, (20, 60, 20), (0, 30, 0))
    draw_grid(surface, alpha=20)
    
    for particle in particles:
        particle.update()
        particle.draw(surface)
        if particle.is_dead():
            particles.remove(particle)
    
    if random.random() < 0.1 and len(particles) < 50:
        particles.append(Particle(
            random.randint(0, WIDTH),
            random.randint(0, HEIGHT),
            random.choice([GREEN, LIGHT_GREEN, YELLOW, GOLD]),
            lifespan=random.randint(40, 80)
        ))
    
    title_surface = pygame.Surface((WIDTH, 200), pygame.SRCALPHA)
    draw_text("🐍 贪吃蛇游戏 🐍", font_title, GREEN, 
             WIDTH // 2, 80, title_surface)
    draw_text("经典休闲游戏 - 优化版", font_medium, LIGHT_GREEN,
             WIDTH // 2, 140, title_surface)
    surface.blit(title_surface, (0, 50))
    
    if high_score > 0:
        high_score_bg = pygame.Surface((200, 50), pygame.SRCALPHA)
        high_score_bg.fill((0, 0, 0, 100))
        pygame.draw.rect(high_score_bg, GOLD, high_score_bg.get_rect(), 2, border_radius=10)
        surface.blit(high_score_bg, (WIDTH // 2 - 100, 200))
        draw_text(f"最高分: {high_score}", font_medium, GOLD,
                 WIDTH // 2, 215, surface)
    
    draw_text("请选择难度开始游戏：", font_medium, WHITE,
             WIDTH // 2, 280, surface)
    
    button_width = 200
    button_height = 60
    button_spacing = 30
    
    levels = [
        ("初级 (慢速)", GREEN, LIGHT_GREEN, "适合新手练习"),
        ("中级 (中速)", YELLOW, ORANGE, "标准游戏速度"),
        ("高级 (快速)", ORANGE, RED, "需要快速反应"),
        ("专家级 (极速)", RED, (255, 100, 100), "极限挑战模式"),
    ]
    
    buttons = []
    start_y = 320
    
    for i, (text, color, hover_color, desc) in enumerate(levels):
        row = i // 2
        col = i % 2
        x = WIDTH // 2 - button_width - button_spacing // 2 + col * (button_width + button_spacing)
        y = start_y + row * (button_height + 40)
        
        button = Button(x, y, button_width, button_height, text, color, hover_color)
        buttons.append((button, i + 1, desc))
    
    return buttons

def show_pause_screen(surface, score, level):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surface.blit(overlay, (0, 0))
    
    pause_box = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 200, 500, 400)
    pygame.draw.rect(surface, DARK_GRAY, pause_box, border_radius=20)
    pygame.draw.rect(surface, GRAY, pause_box, 4, border_radius=20)
    
    inner_box = pause_box.copy()
    inner_box.inflate_ip(-10, -10)
    pygame.draw.rect(surface, (40, 40, 40), inner_box, border_radius=15)
    
    draw_text("⏸ 游戏暂停", font_large, YELLOW,
             pause_box.centerx, pause_box.y + 50, surface)
    
    draw_text(f"当前得分: {score}", font_medium, GREEN,
             pause_box.centerx, pause_box.y + 120, surface)
    
    level_names = ["初级", "中级", "高级", "专家级"]
    draw_text(f"当前难度: {level_names[level-1]}", font_medium, CYAN,
             pause_box.centerx, pause_box.y + 170, surface)
    
    button_width = 180
    button_height = 55
    button_spacing = 30
    
    buttons_y = pause_box.y + 230
    
    resume_button = Button(
        pause_box.centerx - button_width - button_spacing // 2,
        buttons_y,
        button_width, button_height,
        "继续游戏 (P)", GREEN, LIGHT_GREEN
    )
    
    restart_button = Button(
        pause_box.centerx + button_spacing // 2,
        buttons_y,
        button_width, button_height,
        "重新开始 (R)", ORANGE, YELLOW
    )
    
    quit_button = Button(
        pause_box.centerx - button_width // 2,
        buttons_y + button_height + 20,
        button_width, button_height,
        "退出游戏 (ESC)", RED, (255, 100, 100)
    )
    
    draw_text("提示：按 P 键快速继续游戏", font_small, LIGHT_GRAY,
             pause_box.centerx, pause_box.bottom - 30, surface)
    
    return [resume_button, restart_button, quit_button]

def show_game_over_screen(surface, score, high_score, is_new_high_score, game_time):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    surface.blit(overlay, (0, 0))
    
    game_over_box = pygame.Rect(WIDTH // 2 - 300, HEIGHT // 2 - 220, 600, 440)
    pygame.draw.rect(surface, (40, 20, 20), game_over_box, border_radius=20)
    pygame.draw.rect(surface, RED, game_over_box, 4, border_radius=20)
    
    inner_box = game_over_box.copy()
    inner_box.inflate_ip(-10, -10)
    pygame.draw.rect(surface, (50, 30, 30), inner_box, border_radius=15)
    
    if is_new_high_score:
        draw_text("🎉 新纪录！🎉", font_large, GOLD,
                 game_over_box.centerx, game_over_box.y + 40, surface)
        draw_text("恭喜打破最高分！", font_medium, YELLOW,
                 game_over_box.centerx, game_over_box.y + 85, surface)
    else:
        draw_text("💀 游戏结束", font_large, RED,
                 game_over_box.centerx, game_over_box.y + 50, surface)
    
    score_bg = pygame.Surface((200, 80), pygame.SRCALPHA)
    score_bg.fill((0, 0, 0, 100))
    pygame.draw.rect(score_bg, GREEN, score_bg.get_rect(), 2, border_radius=10)
    surface.blit(score_bg, (game_over_box.centerx - 220, game_over_box.y + 120))
    
    high_score_bg = pygame.Surface((200, 80), pygame.SRCALPHA)
    high_score_bg.fill((0, 0, 0, 100))
    pygame.draw.rect(high_score_bg, GOLD, high_score_bg.get_rect(), 2, border_radius=10)
    surface.blit(high_score_bg, (game_over_box.centerx + 20, game_over_box.y + 120))
    
    draw_text("本次得分", font_small, WHITE,
             game_over_box.centerx - 120, game_over_box.y + 135, surface)
    draw_text(f"{score}", font_large, GREEN,
             game_over_box.centerx - 120, game_over_box.y + 170, surface)
    
    draw_text("最高纪录", font_small, WHITE,
             game_over_box.centerx + 120, game_over_box.y + 135, surface)
    draw_text(f"{high_score}", font_large, GOLD,
             game_over_box.centerx + 120, game_over_box.y + 170, surface)
    
    minutes = int(game_time // 60)
    seconds = int(game_time % 60)
    draw_text(f"游戏时长: {minutes:02d}:{seconds:02d}", font_medium, CYAN,
             game_over_box.centerx, game_over_box.y + 230, surface)
    
    button_width = 200
    button_height = 60
    button_spacing = 40
    
    buttons_y = game_over_box.y + 280
    
    restart_button = Button(
        game_over_box.centerx - button_width - button_spacing // 2,
        buttons_y,
        button_width, button_height,
        "再来一局 (R)", GREEN, LIGHT_GREEN
    )
    
    menu_button = Button(
        game_over_box.centerx + button_spacing // 2,
        buttons_y,
        button_width, button_height,
        "返回主菜单 (M)", BLUE, CYAN
    )
    
    quit_button = Button(
        game_over_box.centerx - button_width // 2,
        buttons_y + button_height + 20,
        button_width, button_height,
        "退出游戏 (Q)", RED, (255, 100, 100)
    )
    
    return [restart_button, menu_button, quit_button]

def save_high_score(score):
    try:
        with open("snake_high_score.txt", "w", encoding="utf-8") as f:
            f.write(str(score))
    except:
        pass

def load_high_score():
    try:
        with open("snake_high_score.txt", "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except:
        return 0

def main():
    game_state = 'START'
    
    snake = Snake()
    food = Food()
    score = 0
    high_score = load_high_score()
    game_time = 0
    is_new_high_score = False
    
    speeds = {
        1: 5,
        2: 8,
        3: 12,
        4: 18
    }
    current_level = 2
    speed = speeds[current_level]
    
    particles = []
    
    restart_confirm = ConfirmDialog(
        "确认重新开始？",
        "当前进度将丢失，确定要重新开始吗？",
        yes_text="确定重开",
        no_text="取消"
    )
    
    quit_confirm = ConfirmDialog(
        "确认退出游戏？",
        "感谢游玩！确定要退出吗？",
        yes_text="退出游戏",
        no_text="取消"
    )
    
    level_buttons = []
    pause_buttons = []
    game_over_buttons = []
    
    mouse_pos = (0, 0)
    mouse_clicked = False
    
    frame_count = 0
    
    while True:
        mouse_clicked = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if game_state == 'PLAYING' or game_state == 'PAUSED':
                    quit_confirm.show()
                else:
                    pygame.quit()
                    sys.exit()
            
            if event.type == pygame.MOUSEMOTION:
                mouse_pos = event.pos
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_clicked = True
            
            if event.type == pygame.KEYDOWN:
                if restart_confirm.visible:
                    result = restart_confirm.handle_event(event, mouse_pos)
                    if result is True:
                        snake = Snake()
                        food = Food(snake.body)
                        score = 0
                        game_time = 0
                        game_state = 'PLAYING'
                    continue
                
                if quit_confirm.visible:
                    result = quit_confirm.handle_event(event, mouse_pos)
                    if result is True:
                        pygame.quit()
                        sys.exit()
                    continue
                
                if game_state == 'START':
                    pass
                
                elif game_state == 'PLAYING':
                    if event.key == pygame.K_UP:
                        snake.change_direction((0, -BLOCK_SIZE))
                    elif event.key == pygame.K_DOWN:
                        snake.change_direction((0, BLOCK_SIZE))
                    elif event.key == pygame.K_LEFT:
                        snake.change_direction((-BLOCK_SIZE, 0))
                    elif event.key == pygame.K_RIGHT:
                        snake.change_direction((BLOCK_SIZE, 0))
                    
                    elif event.key == pygame.K_w:
                        snake.change_direction((0, -BLOCK_SIZE))
                    elif event.key == pygame.K_s:
                        snake.change_direction((0, BLOCK_SIZE))
                    elif event.key == pygame.K_a:
                        snake.change_direction((-BLOCK_SIZE, 0))
                    elif event.key == pygame.K_d:
                        snake.change_direction((BLOCK_SIZE, 0))
                    
                    elif event.key == pygame.K_p or event.key == pygame.K_SPACE:
                        game_state = 'PAUSED'
                    
                    elif event.key == pygame.K_r:
                        restart_confirm.show()
                    
                    elif event.key == pygame.K_1:
                        current_level = 1
                        speed = speeds[current_level]
                    elif event.key == pygame.K_2:
                        current_level = 2
                        speed = speeds[current_level]
                    elif event.key == pygame.K_3:
                        current_level = 3
                        speed = speeds[current_level]
                    elif event.key == pygame.K_4:
                        current_level = 4
                        speed = speeds[current_level]
                    
                    elif event.key == pygame.K_ESCAPE:
                        quit_confirm.show()
                
                elif game_state == 'PAUSED':
                    if event.key == pygame.K_p or event.key == pygame.K_SPACE:
                        game_state = 'PLAYING'
                    elif event.key == pygame.K_r:
                        restart_confirm.show()
                    elif event.key == pygame.K_ESCAPE:
                        quit_confirm.show()
                
                elif game_state == 'GAME_OVER':
                    if event.key == pygame.K_r:
                        snake = Snake()
                        food = Food(snake.body)
                        score = 0
                        game_time = 0
                        is_new_high_score = False
                        game_state = 'PLAYING'
                    elif event.key == pygame.K_m:
                        game_state = 'START'
                    elif event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
        
        if game_state == 'START':
            level_buttons = show_start_screen(screen, particles, high_score)
            
            for button, level, desc in level_buttons:
                button.check_hover(mouse_pos)
                button.draw(screen)
                
                if button.hovered:
                    desc_bg = pygame.Surface((200, 30), pygame.SRCALPHA)
                    desc_bg.fill((0, 0, 0, 150))
                    screen.blit(desc_bg, (button.rect.centerx - 100, button.rect.bottom + 10))
                    draw_text(desc, font_small, WHITE,
                             button.rect.centerx, button.rect.bottom + 25, screen)
                
                if button.is_clicked(mouse_pos, mouse_clicked):
                    current_level = level
                    speed = speeds[current_level]
                    snake = Snake()
                    food = Food(snake.body)
                    score = 0
                    game_time = 0
                    is_new_high_score = False
                    game_state = 'PLAYING'
            
            draw_text("或按数字键 1-4 快速选择难度", font_small, LIGHT_GRAY,
                     WIDTH // 2, HEIGHT - 80, screen)
            draw_text("也可以点击上方按钮开始游戏", font_small, LIGHT_GRAY,
                     WIDTH // 2, HEIGHT - 50, screen)
        
        elif game_state == 'PLAYING':
            frame_count += 1
            if frame_count % 60 == 0:
                game_time += 1
            
            draw_gradient_background(screen, (10, 40, 10), (0, 20, 0))
            draw_grid(screen, alpha=15)
            
            snake.move()
            food.update()
            
            if snake.get_head() == food.position:
                snake.grow = True
                score += food.points
                
                for _ in range(15):
                    particles.append(Particle(
                        food.position[0] + BLOCK_SIZE // 2,
                        food.position[1] + BLOCK_SIZE // 2,
                        food.color,
                        lifespan=random.randint(20, 40)
                    ))
                
                food.regenerate(snake.body)
            
            for particle in particles:
                particle.update()
                particle.draw(screen)
                if particle.is_dead():
                    particles.remove(particle)
            
            if snake.check_collision():
                for _ in range(30):
                    particles.append(Particle(
                        snake.get_head()[0] + BLOCK_SIZE // 2,
                        snake.get_head()[1] + BLOCK_SIZE // 2,
                        RED,
                        lifespan=random.randint(30, 50)
                    ))
                
                if score > high_score:
                    high_score = score
                    save_high_score(high_score)
                    is_new_high_score = True
                else:
                    is_new_high_score = False
                
                game_state = 'GAME_OVER'
            
            snake.draw(screen)
            food.draw(screen)
            draw_hud(screen, score, high_score, current_level, speed, game_time)
            
            clock.tick(speed)
        
        elif game_state == 'PAUSED':
            draw_gradient_background(screen, (10, 40, 10), (0, 20, 0))
            draw_grid(screen, alpha=15)
            snake.draw(screen)
            food.draw(screen)
            
            pause_buttons = show_pause_screen(screen, score, current_level)
            
            for particle in particles:
                particle.update()
                particle.draw(screen)
                if particle.is_dead():
                    particles.remove(particle)
            
            for button in pause_buttons:
                button.check_hover(mouse_pos)
                button.draw(screen)
                
                if button.is_clicked(mouse_pos, mouse_clicked):
                    if button.text.startswith("继续"):
                        game_state = 'PLAYING'
                    elif button.text.startswith("重新"):
                        restart_confirm.show()
                    elif button.text.startswith("退出"):
                        quit_confirm.show()
        
        elif game_state == 'GAME_OVER':
            draw_gradient_background(screen, (30, 10, 10), (10, 0, 0))
            
            for particle in particles:
                particle.update()
                particle.draw(screen)
                if particle.is_dead():
                    particles.remove(particle)
            
            if is_new_high_score and random.random() < 0.2 and len(particles) < 100:
                particles.append(Particle(
                    random.randint(0, WIDTH),
                    random.randint(0, HEIGHT),
                    random.choice([GOLD, YELLOW, WHITE]),
                    lifespan=random.randint(40, 80)
                ))
            
            game_over_buttons = show_game_over_screen(
                screen, score, high_score, is_new_high_score, game_time
            )
            
            for button in game_over_buttons:
                button.check_hover(mouse_pos)
                button.draw(screen)
                
                if button.is_clicked(mouse_pos, mouse_clicked):
                    if button.text.startswith("再来"):
                        snake = Snake()
                        food = Food(snake.body)
                        score = 0
                        game_time = 0
                        is_new_high_score = False
                        game_state = 'PLAYING'
                    elif button.text.startswith("返回"):
                        game_state = 'START'
                    elif button.text.startswith("退出"):
                        pygame.quit()
                        sys.exit()
        
        if restart_confirm.visible:
            if mouse_clicked:
                result = restart_confirm.handle_event(
                    pygame.event.Event(pygame.MOUSEBUTTONDOWN), mouse_pos
                )
                if result is True:
                    snake = Snake()
                    food = Food(snake.body)
                    score = 0
                    game_time = 0
                    game_state = 'PLAYING'
            restart_confirm.draw(screen)
        
        if quit_confirm.visible:
            if mouse_clicked:
                result = quit_confirm.handle_event(
                    pygame.event.Event(pygame.MOUSEBUTTONDOWN), mouse_pos
                )
                if result is True:
                    pygame.quit()
                    sys.exit()
            quit_confirm.draw(screen)
        
        pygame.display.update()
        
        clock.tick(60)

if __name__ == '__main__':
    main()
