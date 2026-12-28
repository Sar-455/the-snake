from random import choice, randint

import pygame
import sys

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
SNAKE_COLOR = (0, 0, 255)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


# Тут опишите все классы игры.

class GameObject:
    """Базовый класс для игровых объектов (змейка, яблоко).

    Хранит цвет объекта. 
    """

    def __init__(self, position=None, body_color=None):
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
    
    """Класс, описывающий змейку и её поведение.
    
    Управляет движением, ростом, обработкой нажатий клавиш,
    проверкой столкновений и отрисовкой змейки.
    """
    def __init__(self, body_color=(0, 255, 0)):
  
        """Определяет начальные параметры змейки: цвет, начальное направление, позицию и длину.
        
        Змейка появляется в центре игрового поля.
        Изначально движется вправо.
        
        Args:
            body_color: Цвет змейки (по умолчанию константа SNAKE_COLOR).
        """

        super().__init__(body_color = body_color)
        self.direction = (1, 0)
        self.next_direction=None
        self.length=1
        self.last=None
        self.positions = [(20, 240)]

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

    def handle_keys(self):
        """Обрабатывает события клавиатуры и обновляет направление змейки.
        
        Реагирует на нажатия стрелок и событие закрытия окна.
        Закрывает игру при попытке выхода через крестик.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.update_direction(UP)
                elif event.key == pygame.K_DOWN:
                    self.update_direction(DOWN)
                elif event.key == pygame.K_LEFT:
                    self.update_direction(LEFT)
                elif event.key == pygame.K_RIGHT:
                    self.update_direction(RIGHT)

    def move(self):
        """Вычисляет новую позицию головы, обновляет список сегментов и длину змейки.
        
        Применяет сохранённое направление, добавляет новую голову в начало списка,
        удаляет последний сегмент, если длина не увеличилась (змейка двигается).
        Реализует эффект «бесконечного поля» (wrap-around) по краям экрана.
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


        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self, screen):
        """Отрисовывает змейку на экране.
        
        Сначала стирает старый хвост (закрашивая его цветом фона), затем рисует
        все сегменты змейки с рамкой.
        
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
            
            
class Apple(GameObject):
    def __init__(self, body_color=APPLE_COLOR):
        super().__init__(body_color=body_color)
        self.randomize_position()

    def randomize_position(self):
        self.position = (
            randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
        )

    def draw(self, screen):
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        
            
def main():
    """Основная функция игры: инициализация, игровой цикл и обработка логики.
    
    Создаёт окно, экземпляры змейки и яблока, запускает бесконечный цикл отрисовки,
    обновления и проверки столкновений.
    """
    # Инициализация PyGame
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Змейка')
    clock = pygame.time.Clock()

    # Создание экземпляров классов
    apple = Apple()
    snake = Snake()

    while True:
        snake.handle_keys()
        snake.move()

        # Съедание яблока
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()

        # Столкновение с собой
        if snake.get_head_position() in snake.positions[1:]:
            pygame.quit()
            sys.exit()

        # Отрисовка
        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw(screen)
        snake.draw(screen)

        # Обновление экрана и ограничение скорости
        pygame.display.update()
        clock.tick(10)


if __name__ == '__main__':
    main()
   
    

        
       
   
    







# # Метод draw класса Snake
# def draw(self):
#     for position in self.positions[:-1]:
#         rect = (pygame.Rect(position, (GRID_SIZE, GRID_SIZE)))
#         pygame.draw.rect(screen, self.body_color, rect)
#         pygame.draw.rect(screen, BORDER_COLOR, rect, 1)
#     # Отрисовка головы змейки
#     head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
#     pygame.draw.rect(screen, self.body_color, head_rect)
#     pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

#     # Затирание последнего сегмента
#     if self.last:
#         last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
#         pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

# Функция обработки действий пользователя
# def handle_keys(game_object):
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             pygame.quit()
#             raise SystemExit
#         elif event.type == pygame.KEYDOWN:
#             if event.key == pygame.K_UP and game_object.direction != DOWN:
#                 game_object.next_direction = UP
#             elif event.key == pygame.K_DOWN and game_object.direction != UP:
#                 game_object.next_direction = DOWN
#             elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
#                 game_object.next_direction = LEFT
#             elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
#                 game_object.next_direction = RIGHT

# Метод обновления направления после нажатия на кнопку
# def update_direction(self):
#     if self.next_direction:
#         self.direction = self.next_direction
#         self.next_direction = None