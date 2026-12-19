import unittest
from engine import calculate, differentiate, integrate, solve_equation, electrical

class EngineTests(unittest.TestCase):
    def test_calculate(self):
        self.assertIn("9", calculate("sqrt(81)"))
    def test_derivative(self):
        self.assertIn("3*x**2", differentiate("x^3"))
    def test_integral(self):
        self.assertIn("x**3", integrate("3*x^2"))
    def test_solve(self):
        self.assertIn("2", solve_equation("x^2 - 4"))
    def test_electrical(self):
        self.assertIn("6 Ω", electrical("V=12,I=2"))
    def test_rejects_unsafe_symbolic_input(self):
        with self.assertRaises(Exception):
            differentiate("__import__('os').system('echo unsafe')")

if __name__ == "__main__":
    unittest.main()
