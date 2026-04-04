import tkinter as tk
import random
import sys

class SnakeSingleton:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if SnakeSingleton._initialized:
            return
        SnakeSingleton._initialized = True
        self.body = [(10, 10), (9, 10), (8, 10)]
        self.direction = 'right'
        self.next_direction = 'right'
    
    def reset(self):
        self.body = [(10, 10), (9, 10), (8, 10)]
        self.direction = 'right'
        self.next_direction = 'right'
    
    def get_head(self):
        return self.body[0]
    
    def move(self):
        self.direction = self.next_direction
        head_x, head_y = self.get_head()
        if self.direction == 'up':
            new_head = (head_x, head_y - 1)
        elif self.direction == 'down':
            new_head = (head_x, head_y + 1)
        elif self.direction == 'left':
            new_head = (head_x - 1, head_y)
        elif self.direction == 'right':
            new_head = (head_x + 1, head_y)
        self.body.insert(0, new_head)
        self.body.pop()
    
    def grow(self):
        tail = self.body[-1]
        self.body.append(tail)
    
    def change_direction(self, new_dir):
        opposite = {'up': 'down', 'down': 'up', 'left': 'right', 'right': 'left'}
        if new_dir != opposite[self.direction]:
            self.next_direction = new_dir

class Food:
    def __init__(self, grid_size, snake):
        self.grid_size = grid_size
        self.snake = snake
        self.position = None
        self.generate()
    
    def generate(self):
        while True:
            x = random.randint(0, self.grid_size - 1)
            y = random.randint(0, self.grid_size - 1)
            if (x, y) not in self.snake.body:
                self.position = (x, y)
                break
    
    def get_position(self):
        return self.position

class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("贪吃蛇游戏")
        self.grid_size = 20
        self.cell_size = 25
        self.score = 0
        self.game_over = False
        self.speed = 150
        
        self.snake = SnakeSingleton()
        self.snake.reset()
        self.food = Food(self.grid_size, self.snake)
        
        self.canvas = tk.Canvas(
            root,
            width=self.grid_size * self.cell_size,
            height=self.grid_size * self.cell_size,
            bg='black'
        )
        self.canvas.pack()
        
        self.score_label = tk.Label(root, text="得分: 0", font=("Arial", 14))
        self.score_label.pack()
        
        self.root.bind('<Key>', self.handle_key)
        
        self.draw()
        self.update()
    
    def handle_key(self, event):
        if self.game_over:
            if event.keysym == 'r':
                self.restart()
            return
        
        key_map = {
            'Up': 'up',
            'Down': 'down',
            'Left': 'left',
            'Right': 'right',
            'w': 'up',
            's': 'down',
            'a': 'left',
            'd': 'right'
        }
        if event.keysym in key_map:
            self.snake.change_direction(key_map[event.keysym])
    
    def check_collision(self):
        head = self.snake.get_head()
        head_x, head_y = head
        
        if head_x < 0 or head_x >= self.grid_size or head_y < 0 or head_y >= self.grid_size:
            return True
        
        if head in self.snake.body[1:]:
            return True
        
        return False
    
    def check_food(self):
        if self.snake.get_head() == self.food.get_position():
            self.snake.grow()
            self.food.generate()
            self.score += 10
            self.score_label.config(text=f"得分: {self.score}")
            return True
        return False
    
    def draw(self):
        self.canvas.delete('all')
        
        for segment in self.snake.body:
            x, y = segment
            self.canvas.create_rectangle(
                x * self.cell_size,
                y * self.cell_size,
                (x + 1) * self.cell_size,
                (y + 1) * self.cell_size,
                fill='green',
                outline='darkgreen'
            )
        
        food_pos = self.food.get_position()
        x, y = food_pos
        self.canvas.create_oval(
            x * self.cell_size,
            y * self.cell_size,
            (x + 1) * self.cell_size,
            (y + 1) * self.cell_size,
            fill='red',
            outline='darkred'
        )
        
        if self.game_over:
            self.canvas.create_text(
                self.grid_size * self.cell_size // 2,
                self.grid_size * self.cell_size // 2,
                text="游戏结束！按 R 重新开始",
                fill='white',
                font=("Arial", 16)
            )
    
    def update(self):
        if not self.game_over:
            self.snake.move()
            if self.check_collision():
                self.game_over = True
            else:
                self.check_food()
            self.draw()
        
        if not self.game_over:
            self.root.after(self.speed, self.update)
    
    def restart(self):
        self.snake.reset()
        self.food.generate()
        self.score = 0
        self.score_label.config(text="得分: 0")
        self.game_over = False
        self.update()

def main():
    root = tk.Tk()
    game = Game(root)
    root.mainloop()

if __name__ == "__main__":
    main()
