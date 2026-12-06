import unittest

from src.Converter import Converter

class TestConverter(unittest.TestCase):

    # ---------- x ∈ [100.7; +∞) -> 1000 ----------
    def test_positive_high_boundary(self):
        self.assertEqual(Converter.convert(100.7), 1000)

    def test_positive_high_above_boundary(self):
        self.assertEqual(Converter.convert(150.0), 1000)

    def test_positive_high_large(self):
        self.assertEqual(Converter.convert(9999.9), 1000)

    # ---------- x ∈ (0; 100.7) -> int(x) ----------
    def test_positive_low_boundary(self):
        self.assertEqual(Converter.convert(0.1), 0)

    def test_positive_below_high_boundary(self):
        self.assertEqual(Converter.convert(100.6), 100)

    def test_positive_middle(self):
        self.assertEqual(Converter.convert(65.7), 65)

    def test_positive_integer_part(self):
        self.assertEqual(Converter.convert(50.9), 50)

    # ---------- x == 0.0 -> ValueError ----------
    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.convert(0.0)

    # ---------- x ∈ [-30.4; 0) -> int(x) - 5 ----------
    def test_negative_low_boundary(self):
        self.assertEqual(Converter.convert(-30.4), -35)  # int(-30.4) = -30, -30 - 5 = -35

    def test_negative_close_to_zero(self):
        self.assertEqual(Converter.convert(-0.1), -5)  # int(-0.1) = 0, 0 - 5 = -5

    def test_negative_middle(self):
        self.assertEqual(Converter.convert(-15.5), -20)  # int(-15.5) = -15, -15 - 5 = -20

    def test_negative_integer(self):
        self.assertEqual(Converter.convert(-20.0), -25)  # int(-20.0) = -20, -20 - 5 = -25

    # ---------- x ∈ (-∞; -30.5] -> -2000 ----------
    def test_negative_high_boundary(self):
        self.assertEqual(Converter.convert(-30.5), -2000)

    def test_negative_high_above_boundary(self):
        self.assertEqual(Converter.convert(-50.0), -2000)

    def test_negative_high_large(self):
        self.assertEqual(Converter.convert(-94.5), -2000)

    def test_negative_high_very_large(self):
        self.assertEqual(Converter.convert(-10000.0), -2000)


if __name__ == "__main__":
    unittest.main()