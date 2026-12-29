import multiprocessing as mp
import os
import sys
import time

sys.path.append(os.getcwd())


def target():
    """Проверка времени импорта модуля the_snake."""
    start = time.perf_counter()
    import the_snake
    elapsed = round(time.perf_counter() - start, 3)
    with open('import_time.txt', 'w', encoding='utf-8') as f:
        f.write(f'Модуль {the_snake.__name__} импортирован за {elapsed} с')


if __name__ == '__main__':
    process = mp.Process(target=target)
    process.start()
    process.join(timeout=1)
