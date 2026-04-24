import pygame
from color_palette import *
import random, time, sys

pygame.init()

WIDTH = 600
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))

CELL = 30

# Fonts for HUD and game over
font_small = pygame.font.SysFont("Verdana", 20)
font_big   = pygame.font.SysFont("Verdana", 50)

# Level settings: (foods needed to advance, fps)
LEVELS = [
    (3, 5),   # Level 1
    (3, 7),   # Level 2
    (4, 9),   # Level 3
    (4, 11),  # Level 4
    (5, 13),  # Level 5
]

def draw_grid():
    for i in range(HEIGHT // CELL):
        for j in range(WIDTH // CELL):
            pygame.draw.rect(screen, colorGRAY, (i * CELL, j * CELL, CELL, CELL), 1)

# Draw walls on the border of the screen
def draw_walls():
    cols = WIDTH  // CELL
    rows = HEIGHT // CELL
    for i in range(cols):
        for j in range(rows):
            if i == 0 or i == cols - 1 or j == 0 or j == rows - 1:
                pygame.draw.rect(screen, colorGRAY, (i * CELL, j * CELL, CELL, CELL))

# Draw score and level on screen
def draw_hud(score, level, foods_eaten, foods_needed):
    score_text = font_small.render(f"Score: {score}", True, colorWHITE)
    level_text = font_small.render(f"Level: {level}  ({foods_eaten}/{foods_needed})", True, colorYELLOW)
    screen.blit(score_text, (10, 10))
    screen.blit(level_text, (350, 10))

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f"{self.x}, {self.y}"

class Snake:
    def __init__(self):
        self.body = [Point(10, 11), Point(10, 12), Point(10, 13)]
        self.dx = 1
        self.dy = 0

    def move(self):
        for i in range(len(self.body) - 1, 0, -1):
            self.body[i].x = self.body[i - 1].x
            self.body[i].y = self.body[i - 1].y

        self.body[0].x += self.dx
        self.body[0].y += self.dy

    def draw(self):
        head = self.body[0]
        pygame.draw.rect(screen, colorRED, (head.x * CELL, head.y * CELL, CELL, CELL))
        for segment in self.body[1:]:
            pygame.draw.rect(screen, colorYELLOW, (segment.x * CELL, segment.y * CELL, CELL, CELL))

    # Check if snake hit itself
    def check_self_collision(self):
        head = self.body[0]
        for segment in self.body[1:]:
            if head.x == segment.x and head.y == segment.y:
                return True
        return False

    # Check if snake hit a wall (border cell)
    def check_wall_collision(self):
        head = self.body[0]
        cols = WIDTH  // CELL
        rows = HEIGHT // CELL
        return head.x <= 0 or head.x >= cols - 1 or head.y <= 0 or head.y >= rows - 1

    # Check if snake ate food
    def check_food_collision(self, food):
        head = self.body[0]
        if head.x == food.pos.x and head.y == food.pos.y:
            self.body.append(Point(head.x, head.y))
            return True
        return False

class Food:
    def __init__(self):
        self.pos = Point(9, 9)

    def draw(self):
        pygame.draw.rect(screen, colorGREEN, (self.pos.x * CELL, self.pos.y * CELL, CELL, CELL))

    # Generate position that avoids walls and snake body
    def generate_random_pos(self, snake_body):
        cols = WIDTH  // CELL
        rows = HEIGHT // CELL
        while True:
            x = random.randint(1, cols - 2)
            y = random.randint(1, rows - 2)
            # Retry if position overlaps snake
            if not any(seg.x == x and seg.y == y for seg in snake_body):
                self.pos.x = x
                self.pos.y = y
                break

# Show game over screen then quit
def game_over(score, level):
    screen.fill(colorRED)
    text1 = font_big.render("Game Over!", True, colorBLACK)
    text2 = font_small.render(f"Score: {score}  Level: {level}", True, colorBLACK)
    screen.blit(text1, (150, 250))
    screen.blit(text2, (200, 320))
    pygame.display.update()
    time.sleep(2)
    pygame.quit()
    sys.exit()

# Game state
score        = 0
level        = 1
foods_eaten  = 0
foods_needed, FPS = LEVELS[0]

clock = pygame.time.Clock()
food  = Food()
snake = Snake()
food.generate_random_pos(snake.body)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT and snake.dx != -1:
                snake.dx, snake.dy = 1, 0
            elif event.key == pygame.K_LEFT and snake.dx != 1:
                snake.dx, snake.dy = -1, 0
            elif event.key == pygame.K_DOWN and snake.dy != -1:
                snake.dx, snake.dy = 0, 1
            elif event.key == pygame.K_UP and snake.dy != 1:
                snake.dx, snake.dy = 0, -1

    screen.fill(colorBLACK)
    draw_grid()
    draw_walls()

    snake.move()

    # Check collisions
    if snake.check_wall_collision() or snake.check_self_collision():
        game_over(score, level)

    # Check if food was eaten
    if snake.check_food_collision(food):
        score       += 10
        foods_eaten += 1
        food.generate_random_pos(snake.body)

        # Level up if enough food eaten
        if foods_eaten >= foods_needed:
            level      += 1
            foods_eaten = 0
            level_index = min(level - 1, len(LEVELS) - 1)
            foods_needed, FPS = LEVELS[level_index]

    snake.draw()
    food.draw()
    draw_hud(score, level, foods_eaten, foods_needed)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()