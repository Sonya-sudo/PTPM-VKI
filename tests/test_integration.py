"""Тесты для проекта «Калькулятор».

Состав:
- 2 юнит-теста (Calculator и Database по отдельности, не дублируют лабу №2)
- 4 интеграционных (Controller + все классы вместе, с mock для IO и Notifier)
"""

import unittest
from unittest.mock import Mock
from unittest.mock import patch
from src.calculator import Calculator
from src.database import Database
from src.notifier import ConsoleNotifier
from src.user_io import ConsoleUserIO
from src.controller import Controller


# ============================================================
# ЮНИТ-ТЕСТЫ (2)
# ============================================================

class TestCalculatorUnit(unittest.TestCase):
    """Юнит-тесты класса Calculator (изолированно от БД и контроллера)."""

    def setUp(self):
        self.calc = Calculator()

    def test_division_by_zero_returns_error(self):
        """Деление на ноль — возвращает ошибку, не бросает исключение."""
        result, error = self.calc.evaluate("10/0")
        self.assertIsNone(result)
        self.assertEqual(error, "Деление на ноль")

    def test_invalid_expression_returns_error(self):
        """Выражение без оператора — ошибка."""
        result, error = self.calc.evaluate("42")
        self.assertIsNone(result)
        self.assertIn("оператор", error)

    def test_non_string_returns_error(self):
        """Не-строка на входе — ошибка."""
        result, error = self.calc.evaluate(42)
        self.assertIsNone(result)
        self.assertIn("строкой", error)

    def test_empty_expression_returns_error(self):
        """Пустое выражение — ошибка."""
        result, error = self.calc.evaluate("")
        self.assertIsNone(result)
        self.assertIn("Пустое", error)

    def test_non_numeric_operands(self):
        """Нечисловые операнды — ошибка."""
        result, error = self.calc.evaluate("a+b")
        self.assertIsNone(result)
        self.assertIn("Нечисловые", error)

    def test_subtraction(self):
        """Вычитание: 7 - 2 = 5."""
        result, error = self.calc.evaluate("7-2")
        self.assertEqual(result, 5.0)
        self.assertEqual(error, "")

    def test_division(self):
        """Деление: 10 / 2 = 5."""
        result, error = self.calc.evaluate("10/2")
        self.assertEqual(result, 5.0)
        self.assertEqual(error, "")


class TestDatabaseUnit(unittest.TestCase):
    """Юнит-тесты класса Database (изолированно от остальных)."""

    def setUp(self):
        self.db = Database(":memory:")

    def tearDown(self):
        self.db.close()

    def test_add_get_delete_roundtrip(self):
        """add → get возвращает данные → delete → get возвращает None."""
        self.db.add("2+2", 4.0)
        self.assertEqual(self.db.get("2+2"), (4.0, ""))

        self.db.delete("2+2")
        self.assertIsNone(self.db.get("2+2"))

    def test_get_missing_returns_none(self):
        """Запрос несуществующей записи возвращает None."""
        self.assertIsNone(self.db.get("999+999"))

    def test_add_overwrites_existing(self):
        """Повторный add обновляет запись."""
        self.db.add("2+2", 4.0)
        self.db.add("2+2", 5.0)  # «перезаписываем»
        self.assertEqual(self.db.get("2+2"), (5.0, ""))

class TestUserIOUnit(unittest.TestCase):
    """Юнит-тесты класса ConsoleUserIO (с подменой input())."""

    @patch("builtins.input", return_value="  2 + 3  ")
    def test_console_user_io_strips_whitespace(self, mock_input):
        """get_expression() читает input() и обрезает пробелы по краям."""
        io = ConsoleUserIO()
        result = io.get_expression()

        self.assertEqual(result, "2 + 3")     # пробелы по краям срезаны
        mock_input.assert_called_once()        # input() действительно вызван

# ============================================================
# ИНТЕГРАЦИОННЫЕ ТЕСТЫ (4) — Controller + несколько классов
# ============================================================

class TestControllerIntegration(unittest.TestCase):
    """Интеграционные тесты: Controller + Database + Calculator + IO + Notifier."""

    def setUp(self):
        self.db = Database(":memory:")
        self.calc = Calculator()
        self.notifier = ConsoleNotifier()

    def tearDown(self):
        self.db.close()

    def test_cache_miss_calculates_saves_and_sends(self):
        """Кэш-мисс: выражение новое → считаем → сохраняем → отправляем."""
        io = Mock(spec=ConsoleUserIO)
        io.get_expression.return_value = "2+3"

        ctrl = Controller(self.calc, self.db, io, self.notifier)
        result, error = ctrl.process()

        self.assertEqual(result, 5.0)
        self.assertEqual(error, "")

        # Сохранено в БД
        self.assertEqual(self.db.get("2+3"), (5.0, ""))

        # Отправлено на «сервер»
        self.assertEqual(len(self.notifier.sent_messages), 1)
        self.assertIn("2+3", self.notifier.sent_messages[0])

    def test_cache_hit_does_not_recalculate(self):
        """Кэш-хит: выражение уже в БД → калькулятор НЕ вызывается."""
        self.db.add("2+3", 5.0)  # уже есть

        calc_mock = Mock(spec=Calculator)  # если вызовут — тест упадёт
        io = Mock(spec=ConsoleUserIO)
        io.get_expression.return_value = "2+3"

        ctrl = Controller(calc_mock, self.db, io, self.notifier)
        result, error = ctrl.process()

        self.assertEqual(result, 5.0)
        calc_mock.evaluate.assert_not_called()   # ключевая проверка интеграции
        self.assertEqual(len(self.notifier.sent_messages), 1)

    def test_error_propagates_through_all_layers(self):
        """Ошибка вычисления проходит через контроллер и сохраняется в БД."""
        io = Mock(spec=ConsoleUserIO)
        io.get_expression.return_value = "10/0"

        ctrl = Controller(self.calc, self.db, io, self.notifier)
        result, error = ctrl.process()

        self.assertIsNone(result)
        self.assertEqual(error, "Деление на ноль")

        # Ошибка сохранена в БД
        cached = self.db.get("10/0")
        self.assertIsNotNone(cached)
        self.assertEqual(cached[1], "Деление на ноль")

        # Отправлено сообщение с ошибкой
        self.assertIn("ОШИБКА", self.notifier.sent_messages[0])

    def test_notifier_called_with_result_string(self):
        """Notifier получает строку с результатом, а не объект."""
        io = Mock(spec=ConsoleUserIO)
        io.get_expression.return_value = "5*4"

        ctrl = Controller(self.calc, self.db, io, self.notifier)
        ctrl.process()

        msg = self.notifier.sent_messages[0]
        self.assertIsInstance(msg, str)
        self.assertIn("20", msg)


    def test_two_calls_cache_hit_on_second(self):
        """Интеграция: второй вызов того же выражения идёт из кэша."""
        io = Mock(spec=ConsoleUserIO)
        io.get_expression.return_value = "7-2"

        calc_mock = Mock(spec=Calculator)
        calc_mock.evaluate.return_value = (5.0, "")

        ctrl = Controller(calc_mock, self.db, io, self.notifier)

        r1, _ = ctrl.process()   # кэш-мисс → вызов calc
        r2, _ = ctrl.process()   # кэш-хит  → без вызова calc

        self.assertEqual(r1, 5.0)
        self.assertEqual(r2, 5.0)
        self.assertEqual(calc_mock.evaluate.call_count, 1)  # ровно один раз
        self.assertEqual(len(self.notifier.sent_messages), 2)


if __name__ == "__main__":
    unittest.main()