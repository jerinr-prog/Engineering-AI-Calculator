import unittest

from engine import calculate, differentiate, integrate, solve_equation, electrical


class EngineTests(unittest.TestCase):
    def test_calculate(self):
        self.assertIn("9", calculate("sqrt(81)"))

    def test_calculate_power_and_constants(self):
        self.assertIn("9", calculate("3^2"))

    def test_sine_uses_radians_by_default(self):
        self.assertIn("1.0", calculate("sin(pi/2)"))

    def test_sine_degree_mode(self):
        self.assertIn("1.0", calculate("sin(90)", "deg"))

    def test_inverse_sine_returns_degrees_in_degree_mode(self):
        self.assertIn("90.0", calculate("asin(1)", "deg"))

    def test_invalid_angle_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate("sin(90)", "grads")

    def test_square_root_of_negative_number_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate("sqrt(-1)")

    def test_division_by_zero_is_rejected(self):
        with self.assertRaises(ZeroDivisionError):
            calculate("12/0")

    def test_factorial_limit_is_enforced(self):
        with self.assertRaises(ValueError):
            calculate("factorial(1001)")

    def test_derivative(self):
        self.assertIn("3*x**2", differentiate("x^3"))

    def test_integral(self):
        self.assertIn("x**3", integrate("3*x^2"))

    def test_solve(self):
        self.assertIn("2", solve_equation("x^2 - 4"))

    def test_electrical(self):
        self.assertIn("6 ohm", electrical("V=12,I=2"))

    def test_zero_current_is_reported_not_crash(self):
        self.assertIn("undefined", electrical("V=12,I=0"))

    def test_electrical_current_and_resistance_pair(self):
        result = electrical("I=2,R=5")
        self.assertIn("10 V", result)
        self.assertIn("20 W", result)

    def test_electrical_voltage_and_resistance_pair(self):
        result = electrical("V=12,R=6")
        self.assertIn("2 A", result)
        self.assertIn("24 W", result)

    def test_electrical_power_and_voltage_pair(self):
        result = electrical("P=24,V=12")
        self.assertIn("2 A", result)
        self.assertIn("6 ohm", result)

    def test_electrical_zero_power_is_reported_safely(self):
        result = electrical("P=0,V=12")
        self.assertIn("0 A", result)
        self.assertIn("undefined", result)

    def test_unsupported_electrical_pair_is_explained(self):
        self.assertIn("supported pair", electrical("I=2,P=24"))

    def test_rejects_unsafe_symbolic_input(self):
        with self.assertRaises(Exception):
            differentiate("__import__('os').system('echo unsafe')")

    def test_rejects_boolean_constants(self):
        with self.assertRaises(ValueError):
            calculate("True + 1")

    def test_rejects_non_finite_electrical_input(self):
        with self.assertRaises(ValueError):
            electrical("V=nan,I=2")

    def test_rejects_duplicate_electrical_input(self):
        with self.assertRaises(ValueError):
            electrical("V=12,V=24")

    def test_rejects_extra_electrical_inputs_instead_of_ignoring_them(self):
        with self.assertRaises(ValueError):
            electrical("V=12,I=2,R=100")

    def test_rejects_overflowing_electrical_result(self):
        with self.assertRaises(ValueError):
            electrical("V=1e308,I=1e308")

    def test_rejects_excessive_power(self):
        with self.assertRaises(ValueError):
            calculate("2^1001")


    def test_rejects_oversized_integer_literal(self):
        with self.assertRaises(ValueError):
            calculate("9" * 400)

    def test_rejects_oversized_integer_in_symbolic_expression(self):
        with self.assertRaises(ValueError):
            differentiate(("9" * 400) + "*x")

    def test_rejects_out_of_range_unary_result(self):
        with self.assertRaises(ValueError):
            calculate("-(" + "9" * 400 + ")")

    def test_rejects_oversized_absolute_value(self):
        with self.assertRaises(ValueError):
            calculate("abs(" + "9" * 400 + ")")

    def test_equation_identity_reports_all_real_values(self):
        self.assertIn("All real values", solve_equation("x - x"))

    def test_equation_constant_reports_no_solution(self):
        self.assertIn("No solution", solve_equation("5"))

if __name__ == "__main__":
    unittest.main()
