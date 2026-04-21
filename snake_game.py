# -*- coding: utf-8 -*-
"""
经典贪吃蛇游戏
功能：方向控制、分数统计、难度调节、暂停/重启
"""

import pygame
import random
import sys
import math
import os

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
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('贪吃蛇游戏')

clock = pygame.time.Clock()

def get_chinese_font():
    font_names = [
        'microsoftyahei',
        'simhei',
        'simsun',
        'msyh',
        'meiryo',
        'malgun',
        'arialunicode',
    ]
    
    for font_name in font_names:
        try:
            font_title_test = pygame.font.SysFont(font_name, 48)
            font_large_test = pygame.font.SysFont(font_name, 36)
            font_medium_test = pygame.font.SysFont(font_name, 28)
            font_small_test = pygame.font.SysFont(font_name, 20)
            
            test_render = font_title_test.render("测试", True, WHITE)
            if test_render:
                return (font_title_test, font_large_test, font_medium_test, font_small_test)
        except:
            continue
    
    default_font = pygame.font.Font(None, 48)
    return (
        pygame.font.Font(None, 48),
        pygame.font.Font(None, 36),
        pygame.font.Font(None, 28),
        pygame.font.Font(None, 20)
    )

font_title, font_large, font_medium, font_small = get_chinese_font()

DIFFICULTY_CONFIG = {
    1: {'name': '初级', 'move_interval': 15, 'color': GREEN, 'desc': '适合新手'},
    2: {'name': '中级', 'move_interval': 10, 'color': YELLOW, 'desc': '标准难度'},
    3: {'name': '高级', 'move_interval': 6, 'color': ORANGE, 'desc': '需要快速反应'},
    4: {'name': '专家级', 'move_interval': 3, 'color': RED, 'desc': '极限挑战'}
}

SCORE_FILE = "snake_score.dat"

def save_high_score(score):
    try:
        with open(SCORE_FILE, "w", encoding="utf-8") as f:
            f.write(str(score))
    except Exception as e:
        print(f"保存分数时出错: {e}")
        pass

def load_high_score():
    try:
        if os.path.exists(SCORE_FILE):
            with open(SCORE_FILE, "r", encoding="utf-8") as f:
                return int(f.read().strip())
    except Exception as e:
        print(f"加载分数时出错: {e}")
        pass
    return 0

def draw_text(surface, text, font, color, x, y, center=True):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_surface, text_rect)
    return text_rect

def draw_gradient_bg(surface, start_color, end_color):
    height = surface.get_height()
    for y in range(height):
        r = int(start_color[0] + (end_color[0] - start_color[0]) * (y / height))
        g = int(start_color[1] + (end_color[1] - start_color[1]) * (y / height))
        b = int(start_color[2] + (end_color[2] - start_color[2]) * (y / height))
        pygame.draw.line(surface, (r, g, b), (0, y), (surface.get_width(), y))

def draw_grid(surface):
    for x in range(0, WIDTH, BLOCK_SIZE):
        pygame.draw.line(surface, (40, 40, 40), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, BLOCK_SIZE):
        pygame.draw.line(surface, (40, 40, 40), (0, y), (WIDTH, y))

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.hovered = False

    def draw(self, surface):
        color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=10)
        draw_text(surface, self.text, font_medium, self.text_color, 
                 self.rect.centerx, self.rect.centery)

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, mouse_pos, mouse_pressed):
        return self.rect.collidepoint(mouse_pos) and mouse_pressed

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
        self.anim_frame = 0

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
        
        self.anim_frame = (self.anim_frame + 1) % 60

    def change_dir(self, new_dir):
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
        for i in range(len(self.body) - 1, -1, -1):
            block = self.body[i]
            x, y = block
            
            if i == 0:
                self._draw_head(surface, x, y)
            elif i == len(self.body) - 1:
                self._draw_tail(surface, x, y)
            else:
                progress = i / len(self.body)
                color = (
                    int(GREEN[0] * (0.7 + progress * 0.3)),
                    int(GREEN[1] * (0.7 + progress * 0.3)),
                    int(GREEN[2] * (0.7 + progress * 0.3))
                )
                pygame.draw.rect(surface, color, (x + 3, y + 3, BLOCK_SIZE - 6, BLOCK_SIZE - 6), border_radius=5)
                pygame.draw.rect(surface, LIGHT_GREEN, (x + 6, y + 6, BLOCK_SIZE - 12, BLOCK_SIZE - 12), border_radius=3)

    def _draw_head(self, surface, x, y):
        pygame.draw.rect(surface, GREEN, (x + 2, y + 2, BLOCK_SIZE - 4, BLOCK_SIZE - 4), border_radius=8)
        pygame.draw.rect(surface, LIGHT_GREEN, (x + 5, y + 5, BLOCK_SIZE - 10, BLOCK_SIZE - 10), border_radius=5)
        
        eye_blink = self.anim_frame % 20 < 2
        
        if self.direction == (BLOCK_SIZE, 0):
            eye1_pos = (x + BLOCK_SIZE * 0.7, y + BLOCK_SIZE * 0.3)
            eye2_pos = (x + BLOCK_SIZE * 0.7, y + BLOCK_SIZE * 0.7)
        elif self.direction == (-BLOCK_SIZE, 0):
            eye1_pos = (x + BLOCK_SIZE * 0.3, y + BLOCK_SIZE * 0.3)
            eye2_pos = (x + BLOCK_SIZE * 0.3, y + BLOCK_SIZE * 0.7)
        elif self.direction == (0, -BLOCK_SIZE):
            eye1_pos = (x + BLOCK_SIZE * 0.3, y + BLOCK_SIZE * 0.3)
            eye2_pos = (x + BLOCK_SIZE * 0.7, y + BLOCK_SIZE * 0.3)
        else:
            eye1_pos = (x + BLOCK_SIZE * 0.3, y + BLOCK_SIZE * 0.7)
            eye2_pos = (x + BLOCK_SIZE * 0.7, y + BLOCK_SIZE * 0.7)
        
        if not eye_blink:
            for ex, ey in [eye1_pos, eye2_pos]:
                pygame.draw.circle(surface, WHITE, (int(ex), int(ey)), 5)
                pygame.draw.circle(surface, BLACK, (int(ex + 1), int(ey)), 3)
        else:
            for ex, ey in [eye1_pos, eye2_pos]:
                pygame.draw.line(surface, BLACK, (int(ex - 4), int(ey)), (int(ex + 4), int(ey)), 2)

    def _draw_tail(self, surface, x, y):
        pygame.draw.rect(surface, DARK_GREEN, (x + 4, y + 4, BLOCK_SIZE - 8, BLOCK_SIZE - 8), border_radius=4)

class Food:
    def __init__(self, snake_body=None):
        self.position = self._generate_pos(snake_body) if snake_body else self._generate_pos()
        self.anim_frame = 0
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

    def _generate_pos(self, snake_body=[]):
        while True:
            x = random.randint(1, GRID_WIDTH - 2) * BLOCK_SIZE
            y = random.randint(1, GRID_HEIGHT - 2) * BLOCK_SIZE
            if (x, y) not in snake_body:
                return (x, y)

    def regenerate(self, snake_body):
        self.position = self._generate_pos(snake_body)
        self.anim_frame = 0
        types = ['normal', 'golden', 'special']
        weights = [70, 10, 20]
        self.food_type = random.choices(types, weights=weights, k=1)[0]
        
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
        self.anim_frame += 1

    def draw(self, surface):
        x, y = self.position
        pulse = abs(math.sin(self.anim_frame * 0.1)) * 3
        
        if self.food_type == 'special':
            self._draw_star(surface, x + BLOCK_SIZE // 2, y + BLOCK_SIZE // 2, pulse)
        else:
            self._draw_apple(surface, x, y, pulse)

    def _draw_apple(self, surface, x, y, pulse):
        p = int(pulse)
        pygame.draw.ellipse(surface, self.color, 
                           (x + 4 - p//2, y + 6 - p//2, BLOCK_SIZE - 8 + p, BLOCK_SIZE - 10 + p))
        pygame.draw.ellipse(surface, 
                           (YELLOW if self.food_type == 'golden' else ORANGE), 
                           (x + 8, y + 10, 6, 8))
        pygame.draw.rect(surface, BROWN, (x + BLOCK_SIZE // 2 - 2, y + 2, 4, 8))
        
        leaf = [(x + BLOCK_SIZE // 2 + 2, y + 6),
                (x + BLOCK_SIZE // 2 + 10, y + 2),
                (x + BLOCK_SIZE // 2 + 8, y + 10)]
        pygame.draw.polygon(surface, (34, 139, 34), leaf)

    def _draw_star(self, surface, cx, cy, pulse):
        size = (BLOCK_SIZE // 2 - 2) + int(pulse)
        points = []
        for i in range(5):
            angle = (i * 72 - 90) * math.pi / 180
            points.append((int(cx + size * math.cos(angle)), 
                          int(cy + size * math.sin(angle))))
            inner_angle = ((i * 72 + 36) - 90) * math.pi / 180
            points.append((int(cx + (size // 2) * math.cos(inner_angle)), 
                          int(cy + (size // 2) * math.sin(inner_angle))))
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.circle(surface, PINK, (cx, cy), 4)

class Particle:
    def __init__(self, x, y, color, life=30):
        self.x = x
        self.y = y
        self.color = color
        self.life = life
        self.max_life = life
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.size = random.randint(3, 8)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.vx *= 0.95
        self.vy *= 0.95

    def draw(self, surface):
        alpha = int(255 * (self.life / self.max_life))
        s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color[:3], alpha), (self.size, self.size), self.size)
        surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))

    def is_dead(self):
        return self.life <= 0

class Dialog:
    def __init__(self, title, message, yes_text="确定", no_text="取消"):
        self.title = title
        self.message = message
        self.yes_text = yes_text
        self.no_text = no_text
        self.visible = False
        self.result = None
        
        dw, dh = 400, 200
        self.rect = pygame.Rect((WIDTH - dw) // 2, (HEIGHT - dh) // 2, dw, dh)
        
        bw, bh, bs = 120, 50, 40
        self.yes_btn = Button(
            self.rect.centerx - bw - bs // 2, self.rect.bottom - 80,
            bw, bh, yes_text, GREEN, LIGHT_GREEN
        )
        self.no_btn = Button(
            self.rect.centerx + bs // 2, self.rect.bottom - 80,
            bw, bh, no_text, RED, (255, 100, 100)
        )

    def show(self):
        self.visible = True
        self.result = None

    def hide(self):
        self.visible = False

    def handle_event(self, event, mouse_pos, mouse_pressed):
        if not self.visible:
            return None
        
        self.yes_btn.update(mouse_pos)
        self.no_btn.update(mouse_pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN and mouse_pressed:
            if self.yes_btn.is_clicked(mouse_pos, mouse_pressed):
                self.result = True
                self.hide()
                return True
            if self.no_btn.is_clicked(mouse_pos, mouse_pressed):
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
        
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=15)
        pygame.draw.rect(surface, GRAY, self.rect, 3, border_radius=15)
        
        draw_text(surface, self.title, font_large, YELLOW, 
                 self.rect.centerx, self.rect.y + 35)
        draw_text(surface, self.message, font_small, WHITE,
                 self.rect.centerx, self.rect.y + 90)
        
        self.yes_btn.draw(surface)
        self.no_btn.draw(surface)

class Game:
    def __init__(self):
        self.state = 'START'
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.high_score = load_high_score()
        self.difficulty = 2
        self.move_timer = 0
        self.game_time = 0
        self.frame_count = 0
        self.particles = []
        
        self.restart_dialog = Dialog("确认重新开始？", "当前进度将丢失", "确定重开", "取消")
        self.quit_dialog = Dialog("确认退出？", "感谢游玩！", "退出游戏", "取消")
        
        self._setup_buttons()

    def _setup_buttons(self):
        bw, bh, bs = 200, 60, 30
        start_y = 320
        
        self.level_btns = []
        for i, level in enumerate(DIFFICULTY_CONFIG.values(), 1):
            row = (i - 1) // 2
            col = (i - 1) % 2
            x = WIDTH // 2 - bw - bs // 2 + col * (bw + bs)
            y = start_y + row * (bh + 40)
            hover_color = tuple(min(c + 50, 255) for c in level['color'])
            btn = Button(x, y, bw, bh, f"{level['name']} (按{i})", 
                        level['color'], hover_color)
            self.level_btns.append((btn, i, level['desc']))
        
        pw, ph, ps = 180, 55, 30
        pause_y = HEIGHT // 2 + 30
        self.pause_btns = [
            Button(WIDTH // 2 - pw - ps // 2, pause_y, pw, ph, 
                  "继续游戏 (P)", GREEN, LIGHT_GREEN),
            Button(WIDTH // 2 + ps // 2, pause_y, pw, ph,
                  "重新开始 (R)", ORANGE, YELLOW),
            Button(WIDTH // 2 - pw // 2, pause_y + ph + 20, pw, ph,
                  "退出游戏 (ESC)", RED, (255, 100, 100))
        ]
        
        gw, gh, gs = 200, 60, 40
        over_y = HEIGHT // 2 + 80
        self.over_btns = [
            Button(WIDTH // 2 - gw - gs // 2, over_y, gw, gh,
                  "再来一局 (R)", GREEN, LIGHT_GREEN),
            Button(WIDTH // 2 + gs // 2, over_y, gw, gh,
                  "返回主菜单 (M)", BLUE, CYAN),
            Button(WIDTH // 2 - gw // 2, over_y + gh + 20, gw, gh,
                  "退出游戏 (Q)", RED, (255, 100, 100))
        ]

    def _reset_game(self):
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.move_timer = 0
        self.game_time = 0
        self.frame_count = 0
        self.particles = []

    def _create_particles(self, x, y, color, count):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def run(self):
        mouse_pos = (0, 0)
        mouse_pressed = False
        
        while True:
            mouse_pressed = False
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    if self.state in ['PLAYING', 'PAUSED']:
                        self.quit_dialog.show()
                    else:
                        pygame.quit()
                        sys.exit()
                
                if event.type == pygame.MOUSEMOTION:
                    mouse_pos = event.pos
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_pressed = True
                
                if event.type == pygame.KEYDOWN:
                    if self._handle_dialogs(event, mouse_pos, mouse_pressed):
                        continue
                    self._handle_keyboard(event)
            
            self._update_buttons(mouse_pos)
            self._handle_clicks(mouse_pos, mouse_pressed)
            self._update_state()
            self._draw_state()
            
            self._draw_particles()
            
            self.restart_dialog.draw(screen)
            self.quit_dialog.draw(screen)
            
            pygame.display.update()
            clock.tick(FPS)

    def _handle_dialogs(self, event, mouse_pos, mouse_pressed):
        if self.restart_dialog.visible:
            result = self.restart_dialog.handle_event(event, mouse_pos, mouse_pressed)
            if result is True:
                self._reset_game()
                self.state = 'PLAYING'
            return True
        
        if self.quit_dialog.visible:
            result = self.quit_dialog.handle_event(event, mouse_pos, mouse_pressed)
            if result is True:
                pygame.quit()
                sys.exit()
            return True
        
        return False

    def _handle_keyboard(self, event):
        if self.state == 'START':
            if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                self.difficulty = int(event.unicode)
                self._reset_game()
                self.state = 'PLAYING'
        
        elif self.state == 'PLAYING':
            if event.key == pygame.K_UP:
                self.snake.change_dir((0, -BLOCK_SIZE))
            elif event.key == pygame.K_DOWN:
                self.snake.change_dir((0, BLOCK_SIZE))
            elif event.key == pygame.K_LEFT:
                self.snake.change_dir((-BLOCK_SIZE, 0))
            elif event.key == pygame.K_RIGHT:
                self.snake.change_dir((BLOCK_SIZE, 0))
            elif event.key in [pygame.K_w, pygame.K_W]:
                self.snake.change_dir((0, -BLOCK_SIZE))
            elif event.key in [pygame.K_s, pygame.K_S]:
                self.snake.change_dir((0, BLOCK_SIZE))
            elif event.key in [pygame.K_a, pygame.K_A]:
                self.snake.change_dir((-BLOCK_SIZE, 0))
            elif event.key in [pygame.K_d, pygame.K_D]:
                self.snake.change_dir((BLOCK_SIZE, 0))
            elif event.key in [pygame.K_p, pygame.K_P, pygame.K_SPACE]:
                self.state = 'PAUSED'
            elif event.key in [pygame.K_r, pygame.K_R]:
                self.restart_dialog.show()
            elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                self.difficulty = int(event.unicode)
            elif event.key == pygame.K_ESCAPE:
                self.quit_dialog.show()
        
        elif self.state == 'PAUSED':
            if event.key in [pygame.K_p, pygame.K_P, pygame.K_SPACE]:
                self.state = 'PLAYING'
            elif event.key in [pygame.K_r, pygame.K_R]:
                self.restart_dialog.show()
            elif event.key == pygame.K_ESCAPE:
                self.quit_dialog.show()
        
        elif self.state == 'GAME_OVER':
            if event.key in [pygame.K_r, pygame.K_R]:
                self._reset_game()
                self.state = 'PLAYING'
            elif event.key in [pygame.K_m, pygame.K_M]:
                self.state = 'START'
            elif event.key in [pygame.K_q, pygame.K_Q, pygame.K_ESCAPE]:
                pygame.quit()
                sys.exit()

    def _update_buttons(self, mouse_pos):
        if self.state == 'START':
            for btn, _, _ in self.level_btns:
                btn.update(mouse_pos)
        elif self.state == 'PAUSED':
            for btn in self.pause_btns:
                btn.update(mouse_pos)
        elif self.state == 'GAME_OVER':
            for btn in self.over_btns:
                btn.update(mouse_pos)

    def _handle_clicks(self, mouse_pos, mouse_pressed):
        if not mouse_pressed:
            return
        
        if self.state == 'START':
            for btn, level, _ in self.level_btns:
                if btn.is_clicked(mouse_pos, mouse_pressed):
                    self.difficulty = level
                    self._reset_game()
                    self.state = 'PLAYING'
        
        elif self.state == 'PAUSED':
            if self.pause_btns[0].is_clicked(mouse_pos, mouse_pressed):
                self.state = 'PLAYING'
            elif self.pause_btns[1].is_clicked(mouse_pos, mouse_pressed):
                self.restart_dialog.show()
            elif self.pause_btns[2].is_clicked(mouse_pos, mouse_pressed):
                self.quit_dialog.show()
        
        elif self.state == 'GAME_OVER':
            if self.over_btns[0].is_clicked(mouse_pos, mouse_pressed):
                self._reset_game()
                self.state = 'PLAYING'
            elif self.over_btns[1].is_clicked(mouse_pos, mouse_pressed):
                self.state = 'START'
            elif self.over_btns[2].is_clicked(mouse_pos, mouse_pressed):
                pygame.quit()
                sys.exit()

    def _update_state(self):
        if self.state == 'PLAYING':
            self.frame_count += 1
            if self.frame_count % FPS == 0:
                self.game_time += 1
            
            self.move_timer += 1
            move_interval = DIFFICULTY_CONFIG[self.difficulty]['move_interval']
            
            if self.move_timer >= move_interval:
                self.move_timer = 0
                self.snake.move()
                
                if self.snake.get_head() == self.food.position:
                    self.snake.grow = True
                    self.score += self.food.points
                    self._create_particles(
                        self.food.position[0] + BLOCK_SIZE // 2,
                        self.food.position[1] + BLOCK_SIZE // 2,
                        self.food.color, 15
                    )
                    self.food.regenerate(self.snake.body)
                
                if self.snake.check_collision():
                    self._create_particles(
                        self.snake.get_head()[0] + BLOCK_SIZE // 2,
                        self.snake.get_head()[1] + BLOCK_SIZE // 2,
                        RED, 30
                    )
                    if self.score > self.high_score:
                        self.high_score = self.score
                        save_high_score(self.high_score)
                    self.state = 'GAME_OVER'
            
            self.food.update()

    def _draw_particles(self):
        for p in self.particles[:]:
            p.update()
            p.draw(screen)
            if p.is_dead():
                self.particles.remove(p)

    def _draw_state(self):
        if self.state == 'START':
            self._draw_start()
        elif self.state == 'PLAYING':
            self._draw_playing()
        elif self.state == 'PAUSED':
            self._draw_paused()
        elif self.state == 'GAME_OVER':
            self._draw_game_over()

    def _draw_start(self):
        draw_gradient_bg(screen, (20, 60, 20), (0, 30, 0))
        
        if random.random() < 0.1 and len(self.particles) < 50:
            self.particles.append(Particle(
                random.randint(0, WIDTH), random.randint(0, HEIGHT),
                random.choice([GREEN, LIGHT_GREEN, YELLOW, GOLD]), 60
            ))
        
        draw_text(screen, "贪吃蛇游戏", font_title, GREEN, WIDTH // 2, 100)
        draw_text(screen, "经典休闲游戏", font_medium, LIGHT_GREEN, WIDTH // 2, 160)
        
        if self.high_score > 0:
            hs_rect = pygame.Rect(WIDTH // 2 - 100, 200, 200, 50)
            pygame.draw.rect(screen, (0, 0, 0, 100), hs_rect, border_radius=10)
            pygame.draw.rect(screen, GOLD, hs_rect, 2, border_radius=10)
            draw_text(screen, f"最高分: {self.high_score}", font_medium, GOLD, WIDTH // 2, 225)
        
        draw_text(screen, "选择难度开始游戏：", font_medium, WHITE, WIDTH // 2, 290)
        
        for btn, level, desc in self.level_btns:
            btn.draw(screen)
            if btn.hovered:
                desc_rect = pygame.Rect(btn.rect.centerx - 100, btn.rect.bottom + 5, 200, 30)
                pygame.draw.rect(screen, (0, 0, 0, 150), desc_rect)
                draw_text(screen, desc, font_small, WHITE, btn.rect.centerx, btn.rect.bottom + 20)
        
        draw_text(screen, "或按数字键 1-4 快速选择", font_small, LIGHT_GRAY, WIDTH // 2, HEIGHT - 80)
        draw_text(screen, "方向键/WASD 控制移动", font_small, LIGHT_GRAY, WIDTH // 2, HEIGHT - 50)

    def _draw_playing(self):
        draw_gradient_bg(screen, (10, 40, 10), (0, 20, 0))
        draw_grid(screen)
        
        self.snake.draw(screen)
        self.food.draw(screen)
        
        hud_rect = pygame.Rect(0, 0, WIDTH, 60)
        pygame.draw.rect(screen, (30, 30, 30), hud_rect)
        pygame.draw.line(screen, GRAY, (0, 60), (WIDTH, 60), 2)
        
        config = DIFFICULTY_CONFIG[self.difficulty]
        draw_text(screen, f"得分: {self.score}", font_medium, GREEN, 80, 30)
        draw_text(screen, f"最高: {self.high_score}", font_small, GOLD, 80, 50)
        draw_text(screen, f"难度: {config['name']}", font_medium, config['color'], WIDTH // 2, 30)
        
        mins = self.game_time // 60
        secs = self.game_time % 60
        draw_text(screen, f"时间: {mins:02d}:{secs:02d}", font_small, CYAN, WIDTH // 2, 50)
        
        draw_text(screen, f"速度: {self.difficulty}级", font_medium, PINK, WIDTH - 80, 30)
        draw_text(screen, "P暂停 | R重开", font_small, LIGHT_GRAY, WIDTH - 80, 50)

    def _draw_paused(self):
        draw_gradient_bg(screen, (10, 40, 10), (0, 20, 0))
        draw_grid(screen)
        self.snake.draw(screen)
        self.food.draw(screen)
        
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        dialog_rect = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 180, 500, 360)
        pygame.draw.rect(screen, DARK_GRAY, dialog_rect, border_radius=20)
        pygame.draw.rect(screen, GRAY, dialog_rect, 4, border_radius=20)
        
        draw_text(screen, "游戏暂停", font_large, YELLOW, dialog_rect.centerx, dialog_rect.y + 40)
        
        config = DIFFICULTY_CONFIG[self.difficulty]
        draw_text(screen, f"当前得分: {self.score}", font_medium, GREEN, dialog_rect.centerx, dialog_rect.y + 100)
        draw_text(screen, f"当前难度: {config['name']}", font_medium, config['color'], dialog_rect.centerx, dialog_rect.y + 145)
        
        for btn in self.pause_btns:
            btn.draw(screen)
        
        draw_text(screen, "按 P 键快速继续", font_small, LIGHT_GRAY, dialog_rect.centerx, dialog_rect.bottom - 25)

    def _draw_game_over(self):
        draw_gradient_bg(screen, (30, 10, 10), (10, 0, 0))
        
        if self.score == self.high_score and self.score > 0:
            if random.random() < 0.2 and len(self.particles) < 100:
                self.particles.append(Particle(
                    random.randint(0, WIDTH), random.randint(0, HEIGHT),
                    random.choice([GOLD, YELLOW, WHITE]), 80
                ))
        
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))
        
        dialog_rect = pygame.Rect(WIDTH // 2 - 300, HEIGHT // 2 - 200, 600, 400)
        pygame.draw.rect(screen, (40, 20, 20), dialog_rect, border_radius=20)
        pygame.draw.rect(screen, RED, dialog_rect, 4, border_radius=20)
        
        if self.score == self.high_score and self.score > 0:
            draw_text(screen, "🎉 新纪录！🎉", font_large, GOLD, dialog_rect.centerx, dialog_rect.y + 35)
            draw_text(screen, "恭喜打破最高分！", font_medium, YELLOW, dialog_rect.centerx, dialog_rect.y + 80)
        else:
            draw_text(screen, "游戏结束", font_large, RED, dialog_rect.centerx, dialog_rect.y + 50)
        
        score_box1 = pygame.Rect(dialog_rect.centerx - 220, dialog_rect.y + 110, 200, 80)
        score_box2 = pygame.Rect(dialog_rect.centerx + 20, dialog_rect.y + 110, 200, 80)
        
        pygame.draw.rect(screen, (0, 0, 0, 100), score_box1)
        pygame.draw.rect(screen, GREEN, score_box1, 2)
        pygame.draw.rect(screen, (0, 0, 0, 100), score_box2)
        pygame.draw.rect(screen, GOLD, score_box2, 2)
        
        draw_text(screen, "本次得分", font_small, WHITE, score_box1.centerx, score_box1.y + 15)
        draw_text(screen, f"{self.score}", font_large, GREEN, score_box1.centerx, score_box1.y + 50)
        
        draw_text(screen, "最高纪录", font_small, WHITE, score_box2.centerx, score_box2.y + 15)
        draw_text(screen, f"{self.high_score}", font_large, GOLD, score_box2.centerx, score_box2.y + 50)
        
        mins = self.game_time // 60
        secs = self.game_time % 60
        draw_text(screen, f"游戏时长: {mins:02d}:{secs:02d}", font_medium, CYAN, dialog_rect.centerx, dialog_rect.y + 215)
        
        for btn in self.over_btns:
            btn.draw(screen)

if __name__ == '__main__':
    game = Game()
    game.run()
