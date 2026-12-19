import unittest
from src.tools import calculate,word_count,execute_tool
class ToolTests(unittest.TestCase):
    def test_calculate(self):self.assertEqual(calculate('2+3*4'),'14')
    def test_parentheses(self):self.assertEqual(calculate('(2+3)*4'),'20')
    def test_word_count(self):self.assertEqual(word_count('a b  c'),'3')
    def test_reject_code(self):
        with self.assertRaises(ValueError):calculate('__import__("os").system("echo unsafe")')
    def test_divide_zero(self):
        with self.assertRaises(ZeroDivisionError):calculate('1/0')
    def test_unknown_tool(self):
        with self.assertRaises(ValueError):execute_tool('shell',{})
    def test_large_power(self):
        with self.assertRaises(ValueError):calculate('2**1000')
