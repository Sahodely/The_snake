"""Игра «Изгиб Питона» на Pygame."""

from random import choice, randint

import pygame

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Изгиб Питона')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игрового объекта."""

    def __init__(self):
        """Задаёт начальную позицию и цвет объекта."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = None

    def draw(self):
        """Отрисовывает объект; переопределяется в дочерних классах."""
        pass


class Apple(GameObject):
    """Яблоко, которое увеличивает длину змейки."""

    def __init__(self):
        """Задаёт цвет и случайную позицию яблока."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position()

    def randomize_position(self):
        """Выбирает случайную клетку игрового поля."""
        self.position = (
            randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
        )

    def draw(self):
        """Рисует яблоко на игровом поле."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка и логика её движения."""

    def __init__(self):
        """Задаёт цвет и начальное состояние змейки."""
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.reset()
        self.direction = RIGHT

    def update_direction(self):
        """Обновляет направление движения змейки."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку на одну клетку."""
        head_x, head_y = self.get_head_position()
        direction_x, direction_y = self.direction

        # Остаток от деления позволяет проходить сквозь границы поля.
        new_head = (
            (head_x + direction_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + direction_y * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        self.last = None

        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Рисует змейку и стирает след хвостового сегмента."""
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        if self.last is not None and self.last not in self.positions:
            rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def reset(self):
        """Возвращает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice((UP, DOWN, LEFT, RIGHT))
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обрабатывает закрытие окна и нажатия клавиш со стрелками."""
    directions = {
        pygame.K_UP: UP,
        pygame.K_DOWN: DOWN,
        pygame.K_LEFT: LEFT,
        pygame.K_RIGHT: RIGHT,
    }

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN and event.key in directions:
            new_direction = directions[event.key]
            opposite = (-game_object.direction[0], -game_object.direction[1])
            if new_direction != opposite:
                game_object.next_direction = new_direction


def place_apple(apple, snake):
    """Размещает яблоко в случайной свободной клетке."""
    occupied = set(snake.positions)
    free_cells = [
        (x, y)
        for x in range(0, SCREEN_WIDTH, GRID_SIZE)
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE)
        if (x, y) not in occupied
    ]
    apple.position = choice(free_cells)


def main():
    """Запускает основной игровой цикл."""
    pygame.init()
    snake = Snake()
    apple = Apple()
    if apple.position in snake.positions:
        place_apple(apple, snake)
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()

        if head == apple.position:
            snake.length += 1
            # Возвращаем удалённый хвост, чтобы змейка выросла сразу.
            if snake.last is not None:
                snake.positions.append(snake.last)
                snake.last = None

            # Если свободных клеток не осталось, начинаем новую игру.
            if snake.length == GRID_WIDTH * GRID_HEIGHT:
                snake.reset()
                screen.fill(BOARD_BACKGROUND_COLOR)
            place_apple(apple, snake)

        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)
            place_apple(apple, snake)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
