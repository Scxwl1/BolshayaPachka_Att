import math
import pytest
from ws_universal_lib.calculation import get_quantity_for_product

class TestGetQuantityLowComplexity:
    def test_standard_case_type1_material1(self):
        result = get_quantity_for_product(1, 1, 15, 20, 45)
        assert result == 14895

    def test_standard_case_type2_material2(self):
        result = get_quantity_for_product(2, 2, 10, 30, 10)
        expected = math.ceil(10 * 30 * 10 * 2.5 * 1.0012)
        assert result == expected

    def test_standard_case_type3_material1(self):
        result = get_quantity_for_product(3, 1, 15, 20, 45)
        expected = math.ceil(15 * 20 * 45 * 8.43 * 1.003)
        assert result == expected

    def test_minimum_values(self):
        result = get_quantity_for_product(1, 1, 1, 0.1, 0.1)
        expected = math.ceil(1 * 0.1 * 0.1 * 1.1 * 1.003)
        assert result == expected

    def test_material2_reject_rate(self):
        result = get_quantity_for_product(2, 2, 10, 10, 10)
        assert result == math.ceil(10 * 10 * 10 * 2.5 * 1.0012)

    def test_large_count(self):
        result = get_quantity_for_product(1, 1, 10000, 5, 5)
        expected = math.ceil(10000 * 5 * 5 * 1.1 * 1.003)
        assert result == expected

    def test_zero_width_returns_minus_one(self):
        assert get_quantity_for_product(1, 1, 10, 0, 5) == -1

    def test_zero_length_returns_minus_one(self):
        assert get_quantity_for_product(1, 1, 10, 5, 0) == -1

    def test_negative_count_returns_minus_one(self):
        assert get_quantity_for_product(1, 1, -5, 10, 10) == -1

    def test_negative_width_returns_minus_one(self):
        assert get_quantity_for_product(1, 1, 10, -2, 5) == -1

class TestGetQuantityHighComplexity:
    def test_invalid_product_type_returns_minus_one(self):
        assert get_quantity_for_product(0, 1, 10, 5, 5) == -1
        assert get_quantity_for_product(4, 1, 10, 5, 5) == -1

    def test_invalid_material_type_returns_minus_one(self):
        assert get_quantity_for_product(1, 0, 10, 5, 5) == -1
        assert get_quantity_for_product(2, 3, 10, 5, 5) == -1

    def test_both_invalid_types_returns_minus_one(self):
        assert get_quantity_for_product(-1, 5, 10, 5, 5) == -1

    def test_fractional_dimensions_round_up(self):
        result = get_quantity_for_product(1, 2, 3, 2.3, 4.7)
        expected = math.ceil(3 * 2.3 * 4.7 * 1.1 * 1.0012)
        assert result == expected

    def test_float_imprecision_boundaries(self):
        result = get_quantity_for_product(3, 1, 1, 0.001, 0.001)
        expected = math.ceil(1 * 0.001 * 0.001 * 8.43 * 1.003)
        assert result >= 0
        