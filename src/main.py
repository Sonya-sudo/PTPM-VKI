"""Точка входа: запуск калькулятора в интерактивном режиме."""

from src.calculator import Calculator
from src.database import Database
from src.user_io import ConsoleUserIO
from src.notifier import ConsoleNotifier
from src.controller import Controller


def main():
    db = Database(":memory:")   # для сохранения между запусками: Database("history.db")
    controller = Controller(
        calculator=Calculator(),
        database=db,
        user_io=ConsoleUserIO(),
        notifier=ConsoleNotifier(),
    )

    print("Калькулятор. Введите 'q' для выхода.")
    while True:
        try:
            expr = input("Введите выражение (например, 2+3) или 'q': ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if expr.lower() == "q":
            break

        # Передаём выражение напрямую, минуя ConsoleUserIO — упрощённый режим
        cached = db.get(expr)
        if cached is not None:
            result, error = cached
        else:
            result, error = controller.calculator.evaluate(expr)
            db.add(expr, result, error)
        if error:
            print(f"  Ошибка: {error}")
        else:
            print(f"  Результат: {result}")

    db.close()
    print("До свидания!")


if __name__ == "__main__":
    main()