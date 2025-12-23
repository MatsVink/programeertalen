import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_SIZE = 800
GRID_SIZE = 20
GRID_COUNT = WINDOW_SIZE // GRID_SIZE
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
GRAY = (128, 128, 128)
BLUE = (0, 0, 255)

# Initialize game window
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption('Snake Game with Obstacles')
clock = pygame.time.Clock()

class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        self.body = [(GRID_COUNT//2, GRID_COUNT//2)]
        self.direction = 'RIGHT'
        self.grow = False

    def move(self):
        head = list(self.body[0])
        
        if self.direction == 'UP':
            head[1] -= 1
        elif self.direction == 'DOWN':
            head[1] += 1
        elif self.direction == 'LEFT':
            head[0] -= 1
        elif self.direction == 'RIGHT':
            head[0] += 1

        # Bounce off walls
        if head[0] < 0:
            head[0] = 0
            self.direction = 'RIGHT'
        elif head[0] >= GRID_COUNT:
            head[0] = GRID_COUNT - 1
            self.direction = 'LEFT'
        elif head[1] < 0:
            head[1] = 0
            self.direction = 'DOWN'
        elif head[1] >= GRID_COUNT:
            head[1] = GRID_COUNT - 1
            self.direction = 'UP'

        self.body.insert(0, tuple(head))
        if not self.grow:
            self.body.pop()
        self.grow = False

    def change_direction(self, new_direction):
        opposites = {'UP': 'DOWN', 'DOWN': 'UP', 'LEFT': 'RIGHT', 'RIGHT': 'LEFT'}
        if opposites[new_direction] != self.direction:
            self.direction = new_direction

class Button:
    def __init__(self, x, y, width, height, text):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = pygame.font.Font(None, 36)
        self.color = BLUE
        self.text_color = WHITE

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

class Game:
    def __init__(self):
        self.snake = Snake()
        self.reset_game()
        # Create restart button
        button_width = 120
        button_height = 40
        button_x = (WINDOW_SIZE - button_width) // 2
        button_y = WINDOW_SIZE // 2 + 50
        self.restart_button = Button(button_x, button_y, button_width, button_height, "Restart")

    def reset_game(self):
        self.snake.reset()
        self.obstacles = self.generate_obstacles(5)
        self.snack = self.generate_snack()
        self.score = 0
        self.game_over = False

    def generate_snack(self):
        while True:
            snack = (random.randint(0, GRID_COUNT-1), random.randint(0, GRID_COUNT-1))
            if snack not in self.snake.body and snack not in self.obstacles:
                return snack

    def generate_obstacles(self, num_obstacles):
        obstacles = set()
        while len(obstacles) < num_obstacles:
            obstacle = (random.randint(0, GRID_COUNT-1), random.randint(0, GRID_COUNT-1))
            if obstacle not in self.snake.body:
                obstacles.add(obstacle)
        return obstacles

    def check_collision(self):
        head = self.snake.body[0]
            
        # Check self collision
        if head in self.snake.body[1:]:
            return True
            
        # Check obstacle collision
        if head in self.obstacles:
            return True
            
        return False

    def update(self):
        if not self.game_over:
            self.snake.move()
            
            # Check if snake ate snack
            if self.snake.body[0] == self.snack:
                self.snake.grow = True
                self.score += 1
                self.snack = self.generate_snack()
            
            # Check for collisions
            if self.check_collision():
                self.game_over = True

    def draw(self):
        screen.fill(BLACK)
        
        # Draw snake
        for segment in self.snake.body:
            pygame.draw.rect(screen, GREEN, 
                           (segment[0]*GRID_SIZE, segment[1]*GRID_SIZE, 
                            GRID_SIZE, GRID_SIZE))
        
        # Draw snack
        pygame.draw.rect(screen, RED, 
                        (self.snack[0]*GRID_SIZE, self.snack[1]*GRID_SIZE, 
                         GRID_SIZE, GRID_SIZE))
        
        # Draw obstacles
        for obstacle in self.obstacles:
            pygame.draw.rect(screen, GRAY, 
                           (obstacle[0]*GRID_SIZE, obstacle[1]*GRID_SIZE, 
                            GRID_SIZE, GRID_SIZE))
        
        # Draw score
        font = pygame.font.Font(None, 36)
        score_text = font.render(f'Score: {self.score}', True, WHITE)
        screen.blit(score_text, (10, 10))
        
        if self.game_over:
            game_over_text = font.render('Game Over!', True, WHITE)
            screen.blit(game_over_text, 
                       (WINDOW_SIZE//2 - game_over_text.get_width()//2, 
                        WINDOW_SIZE//2 - game_over_text.get_height()//2))
            self.restart_button.draw(screen)
        
        pygame.display.flip()

def main():
    game = Game()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN and not game.game_over:
                if event.key == pygame.K_UP:
                    game.snake.change_direction('UP')
                elif event.key == pygame.K_DOWN:
                    game.snake.change_direction('DOWN')
                elif event.key == pygame.K_LEFT:
                    game.snake.change_direction('LEFT')
                elif event.key == pygame.K_RIGHT:
                    game.snake.change_direction('RIGHT')

            if event.type == pygame.MOUSEBUTTONDOWN and game.game_over:
                if game.restart_button.is_clicked(event.pos):
                    game.reset_game()
        
        game.update()
        game.draw()
        clock.tick(10)  # Control game speed

if __name__ == "__main__":
    main()