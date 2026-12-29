"""Модуль с игрой «Змейка»."""
import sys
from random import randint

import pygame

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

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игрового объекта."""

    def __init__(self, position=(0, 0), body_color=None):
        """Задаёт начальные параметры объекта: цвет и позицию.

        Args:
            position: Позиция объекта (x, y).
            body_color: Цвет объекта в формате RGB.
        """
        self.position = position
        self.body_color = body_color

    def draw(self, screen):
        """Отрисовывает объект на экране.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
        """
        pass


class Snake(GameObject):
    """Класс змейки: управляет движением, ростом и отрисовкой."""

    def __init__(self, body_color=SNAKE_COLOR):
        """Инициализирует змейку.

        Args:
            body_color: Цвет змейки.
        """
        super().__init__(body_color=body_color)
        self.direction = (1, 0)
        self.next_direction = None
        self.length = 1
        self.last = None
        self.positions = [(320, 240)]

    def get_head_position(self):
        """Возвращает координаты головы змейки.

        Returns:
            Координаты (x, y) головы змейки.
        """
        return self.positions[0]

    def update_direction(self, new_direction):
        """Обновляет направление движения, если оно не противоречит текущему.

        Запрещает разворот на 180 градусов (нельзя укусить себя за хвост).
        Новое направление сохраняется в буфер next_direction.

        Args:
            new_direction: Новое направление (вектор смещения).
        """
        dx, dy = new_direction
        cur_dx, cur_dy = self.direction
        # Разворот на 180 градусов запрещён — змейка не врезается в себя задом
        if (dx, dy) != (-cur_dx, -cur_dy):
            self.next_direction = new_direction

    def move(self):
        """Вычисляет новую позицию головы, обновляет длину змейки.

        Добавляет новую голову в начало,
        удаляет последний сегмент, если длина не увеличилась.
        Реализует эффект «бесконечного поля» по краям экрана.
        """
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        # Вычисляем новую позицию с учётом переноса через края экрана
        new_head = (
            (head_x + dx * GRID_SIZE) % (GRID_WIDTH * GRID_SIZE),
            (head_y + dy * GRID_SIZE) % (GRID_HEIGHT * GRID_SIZE)
        )

        # Если голова врезалась в собственное тело — начинаем заново
        if new_head in self.positions:
            self.reset()
        else:
            self.positions.insert(0, new_head)
            if len(self.positions) > self.length:
                self.last = self.positions.pop()

    def eat_apple(self):
        """Увеличивает длину змейки при поедании яблока."""
        self.length += 1

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.positions = [(320, 240)]
        self.direction = (1, 0)
        self.next_direction = None
        self.length = 1
        self.last = None

    def draw(self, screen):
        """Отрисовывает змейку на экране.

        Сначала стирает старый хвост (закрашивая его цветом фона), затем
        рисует все сегменты змейки с рамкой.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
        """
        # Стираем старый хвост, если он был
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

        # Рисуем все сегменты змейки
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


def handle_keys(snake):
    """Обрабатывает нажатия клавиш и обновляет направление змейки."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and snake.direction != DOWN:
                snake.update_direction(UP)
            elif event.key == pygame.K_DOWN and snake.direction != UP:
                snake.update_direction(DOWN)
            elif event.key == pygame.K_LEFT and snake.direction != RIGHT:
                snake.update_direction(LEFT)
            elif event.key == pygame.K_RIGHT and snake.direction != LEFT:
                snake.update_direction(RIGHT)


class Apple(GameObject):
    """Класс яблока: хранит позицию и отрисовывает его."""

    def __init__(self, body_color=APPLE_COLOR):
        """Инициализирует яблоко с заданным цветом.

        Args:
            body_color: Цвет яблока.
        """
        super().__init__(body_color=body_color)
        self.randomize_position()

    def randomize_position(self):
        """Размещает яблоко в случайной точке поля."""
        self.position = (
            randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
        )

    def draw(self, screen):
        """Отрисовывает яблоко на экране.

        Args:
            screen (pygame.Surface): Поверхность для отрисовки.
        """
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


def main():
    """Основной игровой цикл."""
    apple = Apple()
    snake = Snake()

    pygame.init()
    # Настройка игрового окна:
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

    # Заголовок окна игрового поля:
    pygame.display.set_caption('Змейка')

    while True:
        screen.fill(BOARD_BACKGROUND_COLOR)
        handle_keys(snake)
        snake.move()
        if snake.get_head_position() == apple.position:
            apple.randomize_position()
            snake.eat_apple()

        snake.draw(screen)
        apple.draw(screen)
        pygame.display.update()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
