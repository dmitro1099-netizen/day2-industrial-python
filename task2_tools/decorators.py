from collections.abc import Callable
from functools import lru_cache, wraps
from time import perf_counter, sleep
from typing import ParamSpec, TypeVar
P = ParamSpec("P")
R = TypeVar("R")
def timed(func: Callable[P, R]) -> Callable[P, R]:
    """Печатает время выполнения функции."""
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        started = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = perf_counter() - started
            print(f"{func.__name__}: {elapsed:.4f} сек.")
    return wrapper
def retry(
    attempts: int = 3,
    base_delay: float = 0.5,
    exceptions: tuple[type[Exception], ...] = (TimeoutError,),
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Повторяет вызов при заданных ошибках с экспоненциальной задержкой."""
    if attempts < 1:
        raise ValueError("attempts должен быть не меньше 1")
    if base_delay < 0:
        raise ValueError("base_delay не может быть отрицательным")
    def decorate(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    if attempt == attempts - 1:
                        raise
                    sleep(base_delay * (2 ** attempt))
            raise AssertionError("Недостижимая ветка")
        return wrapper
    return decorate
@lru_cache(maxsize=128)
def square(number: int) -> int:
    """Пример кэшируемой функции; аргумент должен быть хешируемым."""
    print(f"Вычисляю квадрат для {number}")
    return number * number
@timed
def sum_squares(limit: int) -> int:
    return sum(square(number) for number in range(limit))
if __name__ == "__main__":
    print(sum_squares(5))
    print(sum_squares(5))  # Повторные вызовы square берутся из кэша.