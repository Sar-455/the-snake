import multiprocessing as mp
import sys
import os
import time

sys.path.append(os.getcwd())


def target():
    import the_snake


if __name__ == '__main__':
    process = mp.Process(target=target)
    start = time.perf_counter()
    process.start()
    process.join(timeout=1)
    print('alive:', process.is_alive())
    print('elapsed:', round(time.perf_counter() - start, 3))
