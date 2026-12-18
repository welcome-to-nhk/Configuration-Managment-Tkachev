"""Тесты базовых лексем: комментариев, чисел, строк и имен."""

import unittest
from src.evaluator import translate_text


class TestLexerLiterals(unittest.TestCase):
    """Проверка разбора примитивных значений и комментариев."""

    def test_integers_and_negative_numbers(self) -> None:
        """Проверяет положительные, отрицательные и нулевые целые числа."""
        self.assertEqual(translate_text("0"), 0)
        self.assertEqual(translate_text("42"), 42)
        self.assertEqual(translate_text("-17"), -17)

    def test_floating_point_and_scientific_numbers(self) -> None:
        """Проверяет вещественные числа и экспоненциальную запись."""
        self.assertAlmostEqual(translate_text("3.14"), 3.14)
        self.assertAlmostEqual(translate_text("5."), 5.0)
        self.assertAlmostEqual(translate_text(".75"), 0.75)
        self.assertAlmostEqual(translate_text("-2.5e-2"), -0.025)
        self.assertAlmostEqual(translate_text("1E+3"), 1000.0)

    def test_strings(self) -> None:
        """Проверяет разбор строк формата q(...)."""
        self.assertEqual(translate_text("q(Это строка)"), "Это строка")
        self.assertEqual(translate_text("q()"), "")
        self.assertEqual(translate_text("q(host:8080/v1)"), "host:8080/v1")

    def test_multiline_comments(self) -> None:
        """Проверяет игнорирование многострочных комментариев |# ... #|."""
        source = """
        |#
        Комментарий перед значением
        #|
        @{
            |# Комментарий внутри словаря #|
            KEY = [ |# внутри массива #| 1 2 3 ];
        }
        """
        self.assertEqual(translate_text(source), {"KEY": [1, 2, 3]})


if __name__ == "__main__":
    unittest.main()
