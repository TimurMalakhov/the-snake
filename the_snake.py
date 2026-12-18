import random

import pygame as pg

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

SPEED = 10

screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pg.display.set_caption('Змейка')
clock = pg.time.Clock()

DIRECTIONS = {
    (LEFT, pg.K_UP): UP,
    (RIGHT, pg.K_UP): UP,
    (UP, pg.K_LEFT): LEFT,
    (DOWN, pg.K_LEFT): LEFT,
    (UP, pg.K_RIGHT): RIGHT,
    (DOWN, pg.K_RIGHT): RIGHT,
    (LEFT, pg.K_DOWN): DOWN,
    (RIGHT, pg.K_DOWN): DOWN,
}


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self, position=SCREEN_CENTER, body_color=None):
        """Задает начальную позицию и цвет."""
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Метод для отрисовки объекта."""
        raise NotImplementedError('Метод draw должен быть переопределен')

    def draw_cell(self, position, color=None):
        """Отрисовывает одну ячейку."""
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color or self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Класс яблока."""

    def __init__(self, position=SCREEN_CENTER, body_color=APPLE_COLOR,
                 occupied=None):
        """Яблоко красное, появляется в случайном месте."""
        super().__init__(position, body_color)
        self.randomize_position(occupied or [])

    def randomize_position(self, occupied):
        """Выбираем случайные координаты для яблока."""
        while True:
            self.position = (
                random.randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied:
                break

    def draw(self):
        """Отрисовываем яблоко."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Класс змейки."""

    def __init__(self, position=SCREEN_CENTER, body_color=SNAKE_COLOR):
        """Инициализируем змейку и сбрасываем её в начальное состояние."""
        super().__init__(position, body_color)
        self.reset()

    def get_head_position(self):
        """Возвращаем координаты головы змейки."""
        return self.positions[0]

    def update_direction(self, new_direction):
        """Обновляем направление движения."""
        if new_direction:
            self.direction = new_direction

    def move(self):
        """Двигаем змейку на одну клетку."""
        cur_x, cur_y = self.get_head_position()
        dx, dy = self.direction

        new_x = (cur_x + (dx * GRID_SIZE)) % SCREEN_WIDTH
        new_y = (cur_y + (dy * GRID_SIZE)) % SCREEN_HEIGHT

        new_head = (new_x, new_y)
        self.positions.insert(0, new_head)
        self.last = self.positions.pop()

    def draw(self):
        """Рисуем змейку."""
        self.draw_cell(self.positions[0])
        if self.last:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR)

    def reset(self, direction=None):
        """Возвращаем змейку в начальное состояние."""
        self.positions = [self.position]
        self.direction = direction or random.choice(
            [UP, DOWN, LEFT, RIGHT]
        )
        self.last = None


def handle_keys(game_object):
    """Обрабатываем нажатия клавиш."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                pg.quit()
                raise SystemExit
            new_direction = DIRECTIONS.get(
                (game_object.direction, event.key),
                game_object.direction
            )
            game_object.update_direction(new_direction)


def main():
    """Главный цикл игры."""
    pg.init()
    snake = Snake()
    apple = Apple(occupied=snake.positions)

    while True:
        handle_keys(snake)
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.positions.append(snake.last)
            snake.last = None
            apple.randomize_position(snake.positions)
        elif snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()
        pg.display.update()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
