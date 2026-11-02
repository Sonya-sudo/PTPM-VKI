import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.password_validator import validate_password


class TestPasswordValidator(unittest.TestCase):

    def test_valid_latin_password(self):
        """Корректный пароль на латинице."""
        self.assertTrue(validate_password("SecurePass1!"))

    def test_valid_cyrillic_password(self):
        """Корректный пароль на кириллице."""
        self.assertTrue(validate_password("ПарольТест9#"))






    def test_boundary_length_7(self):
        """Длина 7 символов — ниже нижней границы."""
        # 7 символов: 1 заглавная + 1 строчная + 1 цифра + 1 спец + 3 буквы
        self.assertFalse(validate_password("Abcde1!"))

    def test_boundary_length_8(self):
        """Длина 8 символов — нижняя граница (валидно)."""
        self.assertTrue(validate_password("Abcdef1!"))

    def test_boundary_length_20(self):
        """Длина 20 символов — верхняя граница (валидно)."""
        # 4 фиксированных символа: 'A', 'c', '1', '!' + 16 'b' = 20
        password = "A" + "b" * 16 + "c" + "1" + "!"
        self.assertEqual(len(password), 20)
        self.assertTrue(validate_password(password))

    def test_boundary_length_21(self):
        """Длина 21 символ — выше верхней границы."""
        # 4 фиксированных символа + 17 'b' = 21
        password = "A" + "b" * 17 + "c" + "1" + "!"
        self.assertEqual(len(password), 21)
        self.assertFalse(validate_password(password))





    def test_missing_uppercase(self):
        """Нет заглавных букв."""
        self.assertFalse(validate_password("securepass1!"))

    def test_missing_lowercase(self):
        """Нет строчных букв."""
        self.assertFalse(validate_password("SECUREPASS1!"))

    def test_missing_digit(self):
        """Нет цифр."""
        self.assertFalse(validate_password("SecurePassword!"))

    def test_missing_special(self):
        """Нет специальных символов."""
        self.assertFalse(validate_password("SecurePassword1"))

    def test_special_char_outside_alphabet_underscore(self):
        """Символ '_' не входит в разрешённый перечень спецсимволов."""
        self.assertFalse(validate_password("SecurePass1_"))

    def test_special_char_outside_alphabet_question(self):
        """Символ '?' не входит в разрешённый перечень спецсимволов."""
        self.assertFalse(validate_password("SecurePass1?"))





    def test_space_inside_raises_value_error(self):
        """Пробел внутри строки."""
        with self.assertRaises(ValueError):
            validate_password("Pass 1234!")

    def test_space_at_start_raises_value_error(self):
        """Пробел в начале строки."""
        with self.assertRaises(ValueError):
            validate_password(" Pass1234!")

    def test_space_at_end_raises_value_error(self):
        """Пробел в конце строки."""
        with self.assertRaises(ValueError):
            validate_password("Pass1234! ")






    def test_none_raises_type_error(self):
        """None вместо str."""
        with self.assertRaises(TypeError):
            validate_password(None)

    def test_int_raises_type_error(self):
        """int вместо str."""
        with self.assertRaises(TypeError):
            validate_password(12345678)

    def test_list_raises_type_error(self):
        """list вместо str."""
        with self.assertRaises(TypeError):
            validate_password(["P", "a", "s", "s", "1", "!"])





    def test_empty_string(self):
        """Пустая строка нарушает правила длины и состава."""
        self.assertFalse(validate_password(""))


if __name__ == "__main__":
    unittest.main()