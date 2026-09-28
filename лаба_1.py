import math
import logging
import sys
from typing import Tuple, Dict, Any


def setup_logging(log_file: str = "triangle.log", level: int = logging.DEBUG) -> logging.Logger:
    logger = logging.getLogger("triangle_logger")
    logger.setLevel(level)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)-8s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)  # в консоль — только INFO и выше
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info(f"Логгер инициализирован. Файл логов: {log_file}")
    return logger


# Глобальный логгер
log = setup_logging()


def triangle_info(str1: str, str2: str, str3: str) -> Dict[str, Any]:
    log.info("=" * 60)
    log.info("Начало вычислений. Входные данные: A=%r, B=%r, C=%r",
             str1, str2, str3)

    log.debug("Шаг 1. Парсинг входных строк в числа.")
    try:
        a = float(str1)
        b = float(str2)
        c = float(str3)
        log.debug("Успешно преобразовано: a=%.4f, b=%.4f, c=%.4f", a, b, c)
    except ValueError as e:
        log.error("Ошибка парсинга: '%s', '%s', '%s' — не являются числами. "
                  "Детали: %s", str1, str2, str3, e)
        raise ValueError("Входные данные должны быть числами")

    if a <= 0 or b <= 0 or c <= 0:
        log.error("Обнаружена неположительная длина стороны: a=%.4f, b=%.4f, c=%.4f",
                  a, b, c)
        raise ValueError("Длины сторон должны быть положительными")
    log.debug("Все стороны положительны — проверка пройдена.")

    log.debug("Шаг 2. Проверка неравенства треугольника.")
    cond1 = a + b > c
    cond2 = a + c > b
    cond3 = b + c > a
    log.debug("Проверки: a+b>c → %s, a+c>b → %s, b+c>a → %s",
              cond1, cond2, cond3)

    if not (cond1 and cond2 and cond3):
        log.error("Нарушено неравенство треугольника.")
        raise ValueError("Треугольник с такими сторонами не существует")
    log.info("Треугольник существует — проверка пройдена.")

    log.debug("Шаг 3. Определение вида треугольника по сторонам.")
    eps = 1e-9
    ab_eq = abs(a - b) < eps
    bc_eq = abs(b - c) < eps
    ac_eq = abs(a - c) < eps
    log.debug("Сравнения сторон: |a-b|<eps → %s, |b-c|<eps → %s, |a-c|<eps → %s",
              ab_eq, bc_eq, ac_eq)

    if ab_eq and bc_eq:
        side_type = "равносторонний"
    elif ab_eq or bc_eq or ac_eq:
        side_type = "равнобедренный"
    else:
        side_type = "разносторонний"
    log.info("Вид по сторонам: %s", side_type)

    log.debug("Шаг 4. Определение вида треугольника по углам.")
    sides = sorted([a, b, c])
    a1, b1, c1 = sides[0], sides[1], sides[2]
    log.debug("Отсортированные стороны: a1=%.4f, b1=%.4f, c1=%.4f", a1, b1, c1)

    cos_angle = (a1 * a1 + b1 * b1 - c1 * c1) / (2 * a1 * b1)
    log.debug("cos(угла напротив наибольшей стороны) = %.6f", cos_angle)

    if abs(cos_angle) < eps:
        angle_type = "прямоугольный"
    elif cos_angle > 0:
        angle_type = "остроугольный"
    else:
        angle_type = "тупоугольный"
    log.info("Вид по углам: %s", angle_type)

    log.debug("Шаг 5. Вычисление координат вершин.")
    AB = c1
    AC = b1
    BC = a1
    log.debug("Назначения сторон: AB=%.4f, AC=%.4f, BC=%.4f", AB, AC, BC)

    x1, y1 = 0.0, 0.0
    x2, y2 = AB, 0.0
    log.debug("Вершина 1: (%.4f, %.4f), Вершина 2: (%.4f, %.4f)",
              x1, y1, x2, y2)

    x3 = (AB * AB + AC * AC - BC * BC) / (2 * AB)
    y3_sq = AC * AC - x3 * x3
    log.debug("x3=%.6f, y3²=%.6f", x3, y3_sq)

    if y3_sq < 0:
        log.warning("y3² отрицателен (%.6f) — вероятно, численная погрешность. "
                    "Принимаем y3²=0.", y3_sq)
        y3_sq = 0.0

    y3 = math.sqrt(y3_sq)
    log.debug("Вершина 3: (%.4f, %.4f)", x3, y3)

    vertices = [(x1, y1), (x2, y2), (x3, y3)]
    log.info("Исходные координаты вершин: %s", vertices)

    log.debug("Шаг 6. Масштабирование в поле 100x100 px.")
    field_size = 100
    padding = 5
    available = field_size - 2 * padding
    log.debug("Размер поля: %d, отступ: %d, доступная область: %d",
              field_size, padding, available)

    xs = [v[0] for v in vertices]
    ys = [v[1] for v in vertices]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    width = max_x - min_x
    height = max_y - min_y
    log.debug("Bounding box: x∈[%.4f, %.4f], y∈[%.4f, %.4f]",
              min_x, max_x, min_y, max_y)
    log.debug("Ширина=%.4f, Высота=%.4f", width, height)

    if width < eps and height < eps:
        log.warning("Выр случай — все точки почти совпадают.")
        scale = 1.0
    else:
        scale = min(available / max(width, eps), available / max(height, eps))
    log.debug("Масштабный коэффициент: scale=%.6f", scale)

    offset_x = padding + (available - width * scale) / 2 - min_x * scale
    offset_y = padding + (available - height * scale) / 2 - min_y * scale
    log.debug("Смщения: offset_x=%.4f, offset_y=%.4f", offset_x, offset_y)

    scaled_vertices = [
        (round(x * scale + offset_x, 2), round(y * scale + offset_y, 2))
        for x, y in vertices
    ]
    log.info("Финальные координаты вершин в поле %dx%d: %s",
             field_size, field_size, scaled_vertices)

    result = {
        "sides": {"A": a, "B": b, "C": c},
        "side_type": side_type,
        "angle_type": angle_type,
        "vertices": scaled_vertices,
        "field_size": field_size,
    }
    log.info("Вычисления завершены успешно.")
    return result


if __name__ == "__main__":
    print("=" * 60)
    print("ВЫЧИСЛЕНИЕ ПАРАМЕТРОВ ТРЕУГОЛЬНИКА")
    print("=" * 60)
    print("Введите длины сторон треугольника (пол числа).")
    print("Для выхода введите 'q' или 'exit'.\n")

    while True:
        # Запрос ввода у пользователя
        str1 = input("Введите сторону A: ").strip()
        if str1.lower() in ("q", "exit", "quit"):
            print("\nЗавершение работы. До свидания!")
            break

        str2 = input("Введите сторону B: ").strip()
        if str2.lower() in ("q", "exit", "quit"):
            print("\nЗавершение работы. До свидания!")
            break

        str3 = input("Введите сторону C: ").strip()
        if str3.lower() in ("q", "exit", "quit"):
            print("\nЗавершение работы. До свидания!")
            break

        # Попытка
        try:
            result = triangle_info(str1, str2, str3)
            print("\n" + "-" * 60)
            print("РЕЗ:")
            print(f"    Стороны:      A={result['sides']['A']}, "
                  f"B={result['sides']['B']}, C={result['sides']['C']}")
            print(f"    По сторонам:  {result['side_type']}")
            print(f"    По углам:     {result['angle_type']}")
            print(f"    Вершины (px): {result['vertices']}")
            print(f"    Размер поля:  {result['field_size']}x{result['field_size']}")
            print("-" * 60 + "\n")
        except ValueError as e:
            print(f"\n[ОШИБКА] {e}\n")
            print("Попробуйте снова или введите 'q' для выхода.\n")