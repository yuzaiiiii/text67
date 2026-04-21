import pygame
import random
import sys

pygame.init()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)

BLOCK_SIZE = 20
WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('贪吃蛇游戏')

clock = pygame.time.Clock()

font = pygame.font.SysFont('arial', 25)
large_font = pygame.font.SysFont('arial', 50)


class Snake:
    def __init__(self):
        self.body = [(WIDTH // 2, HEIGHT // 2)]
        self.direction = (BLOCK_SIZE, 0)
        self.grow = False

    def move(self):
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)

        if self.grow:
            self.body = [new_head] + self.body
            self.grow = False
        else:
            self.body = [new_head] + self.body[:-1]

    def change_direction(self, new_dir):
        dir_x, dir_y = self.direction
        new_dir_x, new_dir_y = new_dir

        if (new_dir_x != -dir_x) or (new_dir_y != -dir_y):
            self.direction = new_dir

    def get_head(self):
        return self.body[0]

    def check_collision(self):
        head = self.get_head()

        if head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT:
            return True

        if head in self.body[1:]:
            return True

        return False

    def draw(self):
        for i, block in enumerate(self.body):
            if i == 0:
                pygame.draw.rect(screen, GREEN,
                                 (block[0], block[1], BLOCK_SIZE, BLOCK_SIZE))
                eye1_x = block[0] + BLOCK_SIZE // 4
                eye2_x = block[0] + BLOCK_SIZE * 3 // 4
                eye_y = block[1] + BLOCK_SIZE // 4

                if self.direction == (BLOCK_SIZE, 0):
                    pygame.draw.circle(screen, BLACK,
                                       (eye2_x, eye_y), 3)
                elif self.direction == (-BLOCK_SIZE, 0):
                    pygame.draw.circle(screen, BLACK,
                                       (eye1_x, eye_y), 3)
                elif self.direction == (0, -BLOCK_SIZE):
                    pygame.draw.circle(screen, BLACK,
                                       (eye1_x, eye_y), 3)
                    pygame.draw.circle(screen, BLACK,
                                       (eye2_x, eye_y), 3)
                else:
                    pygame.draw.circle(screen, BLACK,
                                       (eye1_x, block[1] + BLOCK_SIZE * 3 // 4), 3)
                    pygame.draw.circle(screen, BLACK,
                                       (eye2_x, block[1] + BLOCK_SIZE * 3 // 4), 3)
            else:
                pygame.draw.rect(screen, (0, 200, 0),
                                 (block[0], block[1], BLOCK_SIZE, BLOCK_SIZE))
                pygame.draw.rect(screen, WHITE,
                                 (block[0] + 2, block[1] + 2, BLOCK_SIZE - 4, BLOCK_SIZE - 4), 1)


class Food:
    def __init__(self, snake_body=None):
        if snake_body:
            self.position = self.generate_position(snake_body)
        else:
            self.position = self.generate_position()

    def generate_position(self, snake_body=[]):
        while True:
            x = random.randint(0, (WIDTH - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
            y = random.randint(0, (HEIGHT - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE

            if (x, y) not in snake_body:
                return (x, y)

    def regenerate(self, snake_body):
        self.position = self.generate_position(snake_body)

    def draw(self):
        pygame.draw.rect(screen, RED,
                         (self.position[0], self.position[1], BLOCK_SIZE, BLOCK_SIZE))
        pygame.draw.circle(screen, YELLOW,
                           (self.position[0] + BLOCK_SIZE // 2,
                            self.position[1] + BLOCK_SIZE // 4), 3)


def draw_text(text, font, color, x, y):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.center = (x, y)
    screen.blit(text_surface, text_rect)


def show_start_screen():
    screen.fill(BLACK)
    draw_text('贪吃蛇游戏', large_font, GREEN, WIDTH // 2, HEIGHT // 4)
    draw_text('按 空格键 开始游戏', font, WHITE, WIDTH // 2, HEIGHT // 2)
    draw_text('方向键 控制移动', font, WHITE, WIDTH // 2, HEIGHT // 2 + 40)
    draw_text('P键 暂停/继续 | R键 重新开始', font, WHITE, WIDTH // 2, HEIGHT // 2 + 80)
    draw_text('1/2/3/4 键调节难度（速度）', font, WHITE, WIDTH // 2, HEIGHT // 2 + 120)
    pygame.display.update()


def show_game_over_screen(score):
    screen.fill(BLACK)
    draw_text('游戏结束！', large_font, RED, WIDTH // 2, HEIGHT // 4)
    draw_text(f'最终得分: {score}', font, WHITE, WIDTH // 2, HEIGHT // 2)
    draw_text('按 R键 重新开始 或 Q键 退出', font, WHITE, WIDTH // 2, HEIGHT // 2 + 50)
    pygame.display.update()


def show_pause_screen():
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(128)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))
    draw_text('游戏暂停', large_font, YELLOW, WIDTH // 2, HEIGHT // 2)
    draw_text('按 P键 继续游戏', font, WHITE, WIDTH // 2, HEIGHT // 2 + 50)
    pygame.display.update()


def draw_hud(score, speed, level):
    score_text = font.render(f'得分: {score}', True, WHITE)
    speed_text = font.render(f'速度: {level}级', True, WHITE)

    screen.blit(score_text, (10, 10))
    screen.blit(speed_text, (WIDTH - 150, 10))


def main():
    game_state = 'START'

    snake = Snake()
    food = Food()
    score = 0

    speeds = {
        1: 5,
        2: 8,
        3: 12,
        4: 18
    }
    current_level = 2
    speed = speeds[current_level]

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if game_state == 'START':
                    if event.key == pygame.K_SPACE:
                        snake = Snake()
                        food = Food(snake.body)
                        score = 0
                        current_level = 2
                        speed = speeds[current_level]
                        game_state = 'PLAYING'

                elif game_state == 'PLAYING':
                    if event.key == pygame.K_UP:
                        snake.change_direction((0, -BLOCK_SIZE))
                    elif event.key == pygame.K_DOWN:
                        snake.change_direction((0, BLOCK_SIZE))
                    elif event.key == pygame.K_LEFT:
                        snake.change_direction((-BLOCK_SIZE, 0))
                    elif event.key == pygame.K_RIGHT:
                        snake.change_direction((BLOCK_SIZE, 0))

                    elif event.key == pygame.K_p:
                        game_state = 'PAUSED'

                    elif event.key == pygame.K_r:
                        snake = Snake()
                        food = Food(snake.body)
                        score = 0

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

                elif game_state == 'PAUSED':
                    if event.key == pygame.K_p:
                        game_state = 'PLAYING'

                    elif event.key == pygame.K_r:
                        snake = Snake()
                        food = Food(snake.body)
                        score = 0
                        current_level = 2
                        speed = speeds[current_level]
                        game_state = 'PLAYING'

                elif game_state == 'GAME_OVER':
                    if event.key == pygame.K_r:
                        snake = Snake()
                        food = Food(snake.body)
                        score = 0
                        current_level = 2
                        speed = speeds[current_level]
                        game_state = 'PLAYING'
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

        if game_state == 'START':
            show_start_screen()

        elif game_state == 'PLAYING':
            snake.move()

            if snake.get_head() == food.position:
                snake.grow = True
                score += 10
                food.regenerate(snake.body)

            if snake.check_collision():
                game_state = 'GAME_OVER'

            screen.fill(BLACK)
            snake.draw()
            food.draw()
            draw_hud(score, speed, current_level)
            pygame.display.update()

            clock.tick(speed)

        elif game_state == 'PAUSED':
            show_pause_screen()

        elif game_state == 'GAME_OVER':
            show_game_over_screen(score)

        clock.tick(60)


if __name__ == '__main__':
    main()
