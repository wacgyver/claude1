import random
import sys

import pygame


# ----------------------------
# Game configuration constants
# ----------------------------
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 400
CELL_SIZE = 20
FPS = 10

# The game area is a grid; these values tell us
# how many columns/rows fit in the window.
GRID_WIDTH = WINDOW_WIDTH // CELL_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // CELL_SIZE

# ----------------------------
# Color palette (shades of blue)
# ----------------------------
BACKGROUND_COLOR = (8, 20, 38)        # Very dark blue
GRID_COLOR = (18, 44, 78)             # Muted blue for the grid lines
SNAKE_HEAD_COLOR = (96, 165, 250)     # Bright-ish blue for the snake head
SNAKE_BODY_COLOR = (59, 130, 246)     # Slightly darker blue for body
FOOD_COLOR = (147, 197, 253)          # Light blue so food is easy to spot
TEXT_COLOR = (191, 219, 254)          # Soft light blue for text


def random_food_position(snake_positions):
    """
    Return a random grid coordinate that is NOT occupied by the snake.
    This prevents food from spawning inside the snake's body.
    """
    while True:
        position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if position not in snake_positions:
            return position


def draw_grid(surface):
    """
    Draw faint grid lines so the movement cells are easier to see.
    """
    for x in range(0, WINDOW_WIDTH, CELL_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, WINDOW_HEIGHT))
    for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (0, y), (WINDOW_WIDTH, y))


def draw_cell(surface, color, grid_position):
    """
    Draw one square cell at a grid position (col, row).
    We convert from grid coordinates to pixel coordinates.
    """
    x, y = grid_position
    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(surface, color, rect)


def show_text(surface, text, font, x, y):
    """
    Render and draw text to the screen at pixel location (x, y).
    """
    text_surface = font.render(text, True, TEXT_COLOR)
    surface.blit(text_surface, (x, y))


def main():
    # Initialize pygame modules.
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Simple Blue Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 32)
    big_font = pygame.font.SysFont(None, 48)

    # Snake starts with three segments in the center area.
    snake = [(10, 10), (9, 10), (8, 10)]
    direction = (1, 0)  # Moving right initially.

    food = random_food_position(snake)
    score = 0
    game_over = False

    while True:
        # ----------------------------
        # Event handling (input)
        # ----------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Only process arrow keys when game is active.
            if event.type == pygame.KEYDOWN and not game_over:
                # Prevent reversing directly into yourself:
                # if moving right, can't instantly move left, etc.
                if event.key == pygame.K_UP and direction != (0, 1):
                    direction = (0, -1)
                elif event.key == pygame.K_DOWN and direction != (0, -1):
                    direction = (0, 1)
                elif event.key == pygame.K_LEFT and direction != (1, 0):
                    direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                    direction = (1, 0)

            # Allow restarting after game over by pressing R.
            if event.type == pygame.KEYDOWN and game_over and event.key == pygame.K_r:
                snake = [(10, 10), (9, 10), (8, 10)]
                direction = (1, 0)
                food = random_food_position(snake)
                score = 0
                game_over = False

        if not game_over:
            # ----------------------------
            # Update snake position
            # ----------------------------
            head_x, head_y = snake[0]
            dir_x, dir_y = direction
            new_head = (head_x + dir_x, head_y + dir_y)

            # Check wall collision.
            hit_wall = (
                new_head[0] < 0
                or new_head[0] >= GRID_WIDTH
                or new_head[1] < 0
                or new_head[1] >= GRID_HEIGHT
            )

            # Check self collision.
            hit_self = new_head in snake

            if hit_wall or hit_self:
                game_over = True
            else:
                # Add new head position to the front of the snake.
                snake.insert(0, new_head)

                if new_head == food:
                    # Eating food increases score and keeps tail (snake grows).
                    score += 1
                    food = random_food_position(snake)
                else:
                    # If no food eaten, remove last segment (normal movement).
                    snake.pop()

        # ----------------------------
        # Drawing everything
        # ----------------------------
        screen.fill(BACKGROUND_COLOR)
        draw_grid(screen)

        # Draw snake: first segment is head, the rest are body.
        draw_cell(screen, SNAKE_HEAD_COLOR, snake[0])
        for segment in snake[1:]:
            draw_cell(screen, SNAKE_BODY_COLOR, segment)

        # Draw food and score.
        draw_cell(screen, FOOD_COLOR, food)
        show_text(screen, f"Score: {score}", font, 10, 10)

        if game_over:
            show_text(screen, "Game Over", big_font, WINDOW_WIDTH // 2 - 110, WINDOW_HEIGHT // 2 - 40)
            show_text(screen, "Press R to restart", font, WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2 + 5)

        pygame.display.flip()
        clock.tick(FPS)  # Limit game speed.


if __name__ == "__main__":
    main()
