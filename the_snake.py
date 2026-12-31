"""Модуль с игрой «Змейка»."""

from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 10


class GameObject:
    """Базовый класс игрового объекта."""

    def __init__(self, body_color=None):
        """Задаёт начальные параметры объекта: цвет.

        Args:
            body_color: Цвет объекта в формате RGB.
        """
        self.body_color = body_color
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    def draw(self, screen):
        """Отрисовывает объект на экране.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
        """
        raise NotImplementedError('Метод draw должен быть переопределён в наследнике')

    def draw_cell(self, screen, position, cell_color, border_color=None):
        """Рисует одну ячейку поля, при необходимости — с контуром.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
            position: Координаты ячейки.
            cell_color: Цвет заливки ячейки.
            border_color: Цвет контура. Если None — контур не рисуется.
        """
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, cell_color, rect)
        if border_color is not None:
            pg.draw.rect(screen, border_color, rect, 1)


class Snake(GameObject):
    """Класс змейки: движение, рост и отрисовка."""

    def __init__(self, body_color=SNAKE_COLOR):
        """Инициализирует змейку.

        Args:
            body_color: Цвет змейки.
        """
        super().__init__(body_color)
        self.reset()

    def get_head_position(self):
        """Возвращает координаты головы змейки.

        Returns:
            Координаты (x, y) головы змейки.
        """
        return self.positions[0]

    def update_direction(self, new_direction):
        """Обновляет направление движения, если оно не противоположно текущему."""
        direction_x, direction_y = new_direction
        cur_direction_x, cur_direction_y = self.direction
        if (direction_x, direction_y) == (-cur_direction_x, -cur_direction_y):
            return
        self.direction = new_direction

    def move(self):
        """Вычисляет новую позицию головы, обновляет длину змейки.

        Добавляет новую голову в начало,
        удаляет последний сегмент, если длина не увеличилась.
        Реализует эффект «бесконечного поля» по краям экрана.
        """
        head_x, head_y = self.get_head_position()
        direction_x, direction_y = self.direction

        # Вычисляем новую позицию с учётом переноса через края экрана
        self.position = (
            (head_x + direction_x * GRID_SIZE) % (GRID_WIDTH * GRID_SIZE),
            (head_y + direction_y * GRID_SIZE) % (GRID_HEIGHT * GRID_SIZE),
        )
        self.positions.insert(0, self.position)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None


    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.positions = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.length = 1
        self.last = None

    def draw(self, screen):
        """Отрисовывает змейку на экране.

        Сначала стирает старый хвост (закрашивая его цветом фона), затем
        рисует все сегменты змейки с рамкой.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
        """
        if self.last:
            self.draw_cell(screen, self.last, BOARD_BACKGROUND_COLOR)
        for position in self.positions:
            self.draw_cell(screen, position, self.body_color, BORDER_COLOR)


def handle_keys(snake):
    """Обрабатывает нажатия клавиш и обновляет направление змейки.

    Returns:
        True, если игра продолжается, False — если пора завершать.
    """
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            return False
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                pg.quit()
                return False
            if event.key == pg.K_UP and snake.direction != DOWN:
                snake.update_direction(UP)
            elif event.key == pg.K_DOWN and snake.direction != UP:
                snake.update_direction(DOWN)
            elif event.key == pg.K_LEFT and snake.direction != RIGHT:
                snake.update_direction(LEFT)
            elif event.key == pg.K_RIGHT and snake.direction != LEFT:
                snake.update_direction(RIGHT)
    return True


class Apple(GameObject):
    """Класс яблока: хранит позицию и отрисовывает его."""

    def __init__(self, body_color=APPLE_COLOR, occupied_positions=[]):
        """Инициализирует яблоко с заданным цветом.

        Args:
            body_color: Цвет яблока.
            occupied_positions: Список занятых позиций (например, змейка).
        """
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)


    def randomize_position(self, occupied_positions=[]):
        """Размещает яблоко в случайной точке поля, не занятой змейкой.

        Args:
            occupied_positions: Список занятых позиций.
        """
        while True:
            self.position = (
            randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_positions:
                break


    def draw(self, screen):
        """Отрисовывает яблоко на экране.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
        """
        self.draw_cell(screen, self.position, self.body_color, BORDER_COLOR)


def main():
    """Основной игровой цикл."""
    pg.init()
    screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    screen.fill(BOARD_BACKGROUND_COLOR)
    clock = pg.time.Clock()

    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)

    # Заголовок окна игрового поля:
    pg.display.set_caption('Змейка')

    while True:
        if not handle_keys(snake):
            break
        snake.move()

        # Если змейка врезалась в себя — начинаем игру заново:
        if  snake.get_head_position() in snake.positions[1:]:
                snake.reset()
                screen.fill(BOARD_BACKGROUND_COLOR)
                apple.randomize_position(snake.positions)

        if snake.get_head_position() == apple.position:
                apple.randomize_position(snake.positions)
                snake.length += 1


        snake.draw(screen)
        apple.draw(screen)
        pg.display.update()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
       