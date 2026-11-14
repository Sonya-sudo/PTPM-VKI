"""Класс-контроллер: связывает все компоненты в сквозной сценарий."""


class Controller:
    """Бизнес-логика: спросить → проверить БД → посчитать → сохранить → отправить."""

    def __init__(self, calculator, database, user_io, notifier):
        self.calculator = calculator
        self.database = database
        self.user_io = user_io
        self.notifier = notifier

    def process(self) -> tuple:
        """
        Выполнить полный сценарий обработки одного выражения.
        Возвращает (результат, сообщение_об_ошибке).
        """
        expression = self.user_io.get_expression()

        # 1. Проверяем кэш
        cached = self.database.get(expression)
        if cached is not None:
            result, error = cached
        else:
            # 2. Считаем и сохраняем
            result, error = self.calculator.evaluate(expression)
            self.database.add(expression, result, error)

        # 3. Отправляем на «внешний сервер»
        if error:
            message = f"{expression} -> ОШИБКА: {error}"
        else:
            message = f"{expression} = {result}"
        self.notifier.send(message)

        return result, error