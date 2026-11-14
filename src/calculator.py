"""Класс вычислений: простой калькулятор выражений вида 'число операция число'."""


class Calculator:
    """Вычисляет арифметические выражения формата '<a><op><b>'."""

    SUPPORTED_OPS = {"+", "-", "*", "/"}

    def evaluate(self, expression: str) -> tuple:
        """
        Вычисляет выражение.

        :param expression: строка вида "2+3", "10 / 2", "5*4"
        :return: (результат, сообщение_об_ошибке)
                 при успехе — (float, ""), при ошибке — (None, "текст ошибки")
        """
        if not isinstance(expression, str):
            return None, "Выражение должно быть строкой"

        expr = expression.replace(" ", "")
        if not expr:
            return None, "Пустое выражение"

        # Ищем оператор (пропускаем первый символ — там может быть знак минус)
        op_pos = -1
        op_char = ""
        for i, ch in enumerate(expr):
            if ch in self.SUPPORTED_OPS and i > 0:
                op_pos = i
                op_char = ch
                break

        if op_pos == -1:
            return None, "Не найден оператор (+, -, *, /)"

        left_str = expr[:op_pos]
        right_str = expr[op_pos + 1:]

        try:
            left = float(left_str)
            right = float(right_str)
        except ValueError:
            return None, "Нечисловые операнды"

        if op_char == "+":
            return left + right, ""
        if op_char == "-":
            return left - right, ""
        if op_char == "*":
            return left * right, ""
        if op_char == "/":
            if right == 0:
                return None, "Деление на ноль"
            return left / right, ""
