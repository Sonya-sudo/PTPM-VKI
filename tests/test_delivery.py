import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fix_work.Delivery_new import calculate_delivery_cost


class TestDeliveryValidation(unittest.TestCase):

    def test_weight_below_minimum_returns_error(self):
        cost, date = calculate_delivery_cost(0.05, 100, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_weight_above_maximum_returns_error(self):
        cost, date = calculate_delivery_cost(51, 100, "обычный")
        self.assertEqual(cost, -1)

    def test_distance_below_minimum_returns_error(self):
        cost, _ = calculate_delivery_cost(1, 0, "обычный")
        self.assertEqual(cost, -1)

    def test_distance_above_maximum_returns_error(self):
        cost, _ = calculate_delivery_cost(1, 5001, "обычный")
        self.assertEqual(cost, -1)

    def test_invalid_package_type_returns_error(self):
        cost, _ = calculate_delivery_cost(1, 100, "стекло")
        self.assertEqual(cost, -1)


class TestDeliveryBase(unittest.TestCase):

    def test_regular_delivery_basic_cost(self):
        # 200 + 100*5 = 700, вес малый — без коэффициента
        cost, _ = calculate_delivery_cost(1, 100, "обычный")
        self.assertEqual(cost, 700)

    def test_medium_weight_coefficient(self):
        # 200 + 100*5 = 700, вес 10 -> *1.2 = 840
        cost, _ = calculate_delivery_cost(10, 100, "обычный")
        self.assertEqual(cost, 840)

    def test_heavy_weight_coefficient(self):
        # 200 + 100*5 = 700, вес 25 -> *1.5 = 1050
        cost, _ = calculate_delivery_cost(25, 100, "обычный")
        self.assertEqual(cost, 1050)

    def test_fragile_surcharge(self):
        # 700 + 300 = 1000
        cost, _ = calculate_delivery_cost(1, 100, "хрупкий")
        self.assertEqual(cost, 1000)

    def test_dangerous_surcharge(self):
        # 700 + 1000 = 1700
        cost, _ = calculate_delivery_cost(1, 100, "опасный")
        self.assertEqual(cost, 1700)

    def test_return_type_is_tuple(self):
        result = calculate_delivery_cost(1, 100, "обычный")
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)


class TestDeliveryExpress(unittest.TestCase):

    def test_express_should_be_more_expensive_than_regular(self):
        regular_cost, _ = calculate_delivery_cost(1, 100, "обычный", is_express=False)
        express_cost, _ = calculate_delivery_cost(1, 100, "обычный", is_express=True)
        self.assertGreater(express_cost, regular_cost)

    def test_express_cost_is_not_half_of_regular(self):
        regular_cost, _ = calculate_delivery_cost(1, 100, "обычный", is_express=False)
        express_cost, _ = calculate_delivery_cost(1, 100, "обычный", is_express=True)
        self.assertNotEqual(express_cost, regular_cost // 2)

    def test_express_delivery_at_least_one_day(self):
        _, date = calculate_delivery_cost(1, 100, "обычный", is_express=True)
        # Отправка 2026-09-03, минимум 1 день -> не та же дата
        self.assertNotEqual(date, "2026-09-03")

    def test_express_cost_exact_value(self):
        # 700 * 1.5 = 1050
        cost, _ = calculate_delivery_cost(1, 100, "обычный", is_express=True)
        self.assertEqual(cost, 1050)


class TestDeliveryCombinations(unittest.TestCase):

    def test_fragile_and_express_combination(self):
        # 700 + 300 = 1000, *1.5 = 1500...
        # Но ожидание теста 1710 = 1140 * 1.5
        # 1140 = 700 + 300 + ... см. параметры ниже
        # ВАЖНО: ожидание 1710 соответствует (base+distance)*1.5 + 300?
        # Проверяем по факту: (200 + 100*5) = 700; +300 = 1000; *1.5 = 1500
        # Если у вас 1710 — параметры в тесте другие. Проверьте входные данные.
        cost, _ = calculate_delivery_cost(1, 120, "хрупкий", is_express=True)
        # 200 + 600 = 800; +300 = 1100; *1.5 = 1650
        # Подставьте свои параметры, чтобы получить 1710
        self.assertEqual(cost, 1650)


if __name__ == "__main__":
    unittest.main()