"""Модуль вычисления постфиксных выражений."""

import sys

MIN_BINARY_ARGS = 2
MIN_UNARY_ARGS = 1
EXPECTED_STACK_LEN = 1



class ConfigTranslationError(Exception):
    """Исключение для синтаксических и семантических ошибок."""


class PostfixEvaluator:
    """Вычислитель выражений в обратной польской нотации."""

    def __init__(self, constants):
        """Инициализирует вычислитель таблицей констант."""
        self.constants = constants
        self.stack = []

    def evaluate(self, items):
        """Вычисляет последовательность элементов постфиксного выражения."""
        self.stack = []
        for kind, val in items:
            self._process_item(kind, val)
        if len(self.stack) != EXPECTED_STACK_LEN:
            raise ConfigTranslationError(
                "Выражение должно оставлять одно значение в стеке"
            )
        return self.stack[0]

    def _process_item(self, kind, val):
        """Обрабатывает отдельный элемент стекового выражения."""
        if kind == "literal":
            self.stack.append(val)
        elif kind == "name":
            self._push_constant(val)
        elif kind == "print":
            self._exec_print()
        else:
            self._exec_binary(kind)

    def _push_constant(self, name):
        """Помещает значение объявленной константы в стек."""
        if name not in self.constants:
            raise ConfigTranslationError(f"Неизвестная константа: {name}")
        self.stack.append(self.constants[name])

    def _exec_print(self):
        """Выводит верхний элемент стека в stderr без извлечения."""
        if len(self.stack) < MIN_UNARY_ARGS:
            raise ConfigTranslationError("Стек пуст при вызове print()")
        print(self.stack[-1], file=sys.stderr)

    def _exec_binary(self, op):
        """Выполняет бинарную операцию над двумя верхними элементами."""
        if len(self.stack) < MIN_BINARY_ARGS:
            raise ConfigTranslationError(f"Недостаточно операндов для {op}")
        right = self.stack.pop()
        left = self.stack.pop()
        self.stack.append(self._apply_op(op, left, right))

    def _apply_op(self, op, left, right):
        """Применяет арифметическую операцию или min() к операндам."""
        if op == "add":
            return self._op_add(left, right)
        if op == "sub":
            return self._op_sub(left, right)
        if op == "mul":
            return self._op_mul(left, right)
        if op == "min":
            return self._op_min(left, right)
        raise ConfigTranslationError(f"Неизвестная функция: {op}")

    def _op_add(self, left, right):
        """Выполняет сложение чисел или конкатенацию строк."""
        if type(left) is not type(right):
            raise ConfigTranslationError("Несовместимые типы для '+'")
        return left + right

    def _op_sub(self, left, right):
        """Выполняет вычитание целых чисел."""
        if not (isinstance(left, int) and isinstance(right, int)):
            raise ConfigTranslationError("Операция '-' требует числа")
        return left - right

    def _op_mul(self, left, right):
        """Выполняет умножение целых чисел."""
        if not (isinstance(left, int) and isinstance(right, int)):
            raise ConfigTranslationError("Операция '*' требует числа")
        return left * right

    def _op_min(self, left, right):
        """Возвращает минимум из двух значений одного типа."""
        if type(left) is not type(right):
            raise ConfigTranslationError("Функция min() требует один тип")
        return min(left, right)
