"""Tests for the calculation engine (no Qt required)."""

import unittest

from engine import CalculatorEngine, CalcError


class TestCalculatorEngine(unittest.TestCase):
    def setUp(self):
        self.engine = CalculatorEngine()

    def test_basic_addition(self):
        result = self.engine.calculate("2+2")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "4")

    def test_display_symbols_are_converted(self):
        result = self.engine.calculate("6×7")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "42")

    def test_division_by_zero(self):
        result = self.engine.calculate("1/0")
        self.assertFalse(result.is_success)
        self.assertEqual(result.error, CalcError.DIVISION_BY_ZERO)

    def test_invalid_expression(self):
        result = self.engine.calculate("2+*2")
        self.assertFalse(result.is_success)
        self.assertEqual(result.error, CalcError.INVALID_EXPRESSION)

    def test_empty_expression(self):
        result = self.engine.calculate("")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "0")

    def test_sqrt_function(self):
        result = self.engine.apply_function("√", "16")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "4")

    def test_sqrt_of_negative_is_error(self):
        result = self.engine.apply_function("√", "-1")
        self.assertFalse(result.is_success)
        self.assertEqual(result.error, CalcError.MATH_ERROR)

    def test_negate(self):
        self.assertEqual(self.engine.negate("5"), "-5")
        self.assertEqual(self.engine.negate("-5"), "5")

    def test_memory(self):
        self.engine.memory_add("10")
        self.engine.memory_subtract("3")
        self.assertEqual(self.engine.memory_recall(), "7")
        self.engine.memory_clear()
        self.assertEqual(self.engine.memory_recall(), "0")

    def test_double_operator_is_invalid(self):
        """Double operators like ++, **, // should be rejected."""
        # These should all be invalid
        invalid_expressions = ["2++2", "2**2", "2//2", "2+++2", "2**+2"]
        for expr in invalid_expressions:
            result = self.engine.calculate(expr)
            self.assertFalse(result.is_success, f"{expr} should be invalid")
            self.assertEqual(result.error, CalcError.INVALID_EXPRESSION)

    def test_unary_minus_is_allowed(self):
        """Unary minus at the start should be allowed."""
        result = self.engine.calculate("-5+3")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "-2")

    def test_trailing_operator_is_sanitized(self):
        """Expression ending with operator should be handled."""
        result = self.engine.calculate("5+")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "5")

    def test_leading_operators_are_sanitized(self):
        """Leading + or * should be removed."""
        result = self.engine.calculate("+5")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "5")

        result = self.engine.calculate("*5")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "5")

    def test_percent_function(self):
        """Percent function should divide by 100."""
        result = self.engine.apply_function("%", "200")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "2")

    def test_square_function(self):
        """Square function should work correctly."""
        result = self.engine.apply_function("x²", "5")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "25")

        result = self.engine.apply_function("x²", "-3")
        self.assertTrue(result.is_success)
        self.assertEqual(result.value, "9")


if __name__ == "__main__":
    unittest.main()
