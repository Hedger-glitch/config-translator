"""Тесты для всех конструкций учебного конфигурационного языка."""

from contextlib import redirect_stderr
import io
import unittest
import xml.etree.ElementTree as ET
from src.evaluator import ConfigTranslationError
from src.translator import translate_config


class TestConfigTranslator(unittest.TestCase):
    """Набор модульных тестов транслятора."""

    def _to_root(self, text):
        """Транслирует текст и возвращает корень XML-дерева."""
        xml_str = translate_config(text)
        return ET.fromstring(xml_str)

    def test_comments(self):
        """Проверяет однострочные и многострочные комментарии."""
        cfg = """
        C Однострочный комментарий
        |# 
            Многострочный комментарий
        #|
        [
            first => 1, C Комментарий в конце строки
            second => q(ok) |# Встроенный комментарий #|    
        ]
        """
        root = self._to_root(cfg)
        self.assertEqual(root.find("first").text, "1")
        self.assertEqual(root.find("second").text, "ok")

    def test_numbers_and_strings(self):
        """Проверяет числа со знаком, ноль и строки q(...)."""
        cfg = """
        [
            pos => +42,
            neg => -15,
            zero => 0,
            greeting => q(Привет, мир! 123)
        ]
        """
        root = self._to_root(cfg)
        self.assertEqual(root.find("pos").text, "42")
        self.assertEqual(root.find("neg").text, "-15")
        self.assertEqual(root.find("zero").text, "0")
        self.assertEqual(root.find("greeting").text, "Привет, мир! 123")

    def test_nested_dictionaries(self):
        """Проверяет многоуровневую вложенность словарей."""
        cfg = """
        [
            level_one => [
                level_two => [
                    level_three => q(deep),
                    items => 10
                ]
            ]
        ]
        """
        root = self._to_root(cfg)
        path = "level_one/level_two/level_three"
        self.assertEqual(root.find(path).text, "deep")
        self.assertEqual(root.find("level_one/level_two/items").text, "10")

    def test_const_expressions(self):
        """Проверяет константы, +, -,  * и min()."""
        cfg = """
        set base = 10;
        set delta = -3;
        set sub_cfg = [
            port => ^{base 8000 +}
        ];
        [
            add_res => ^{base 5 +},
            sub_res => ^{base 4 -},
            mul_res => ^{base 3 *},
            min_res => ^{base delta min()},
            nested_res => ^{base 2 * 5 - 10 min()}
        ]
        """
        root = self._to_root(cfg)
        self.assertEqual(root.find("add_res").text, "15")
        self.assertEqual(root.find("sub_res").text, "6")
        self.assertEqual(root.find("mul_res").text, "30")
        self.assertEqual(root.find("min_res").text, "-3")
        self.assertEqual(root.find("nested_res").text, "10")

    def test_print_function(self):
        """Проверяет функцию print() в постфиксном выражении."""
        cfg = """
        set val = 77;
        [
            computed => ^{val print() 3 +}
        ]
        """
        buf = io.StringIO()
        with redirect_stderr(buf):
            root = self._to_root(cfg)
        self.assertEqual(buf.getvalue().strip(), "77")
        self.assertEqual(root.find("computed").text, "80")

    def test_syntax_and_semantic_errors(self):
        """Проверяет диагностику синтаксических и семантических ошибок."""
        invalid_cases = [
            "[ a => ^{unknown 1 +} ]",
            "[ a => 1 ",
            "[ BadName => 1 ]",
            "[ num => 012 ]",
            "[res => ^{5 +} ]",
            "[ dup => 1, dup => 2 ]",
        ]
        for case in invalid_cases:
            with self.assertRaises(ConfigTranslationError):
                translate_config(case)


if __name__ == "__main__":
    unittest.main()