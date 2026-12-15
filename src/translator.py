"""Модуль синтаксического преобразования и генерации XML."""

import xml.etree.ElementTree as ET
from xml.dom import minidom
from lark import Lark, Token, Tree
from lark.exceptions import LarkError
from src.evaluator import ConfigTranslationError, PostfixEvaluator
from src.grammar import CONFIG_GRAMMAR

STRING_PREFIX_LEN = 2
STRING_SUFFIX_LEN = 1

TOKEN_MAP = {
    "OP_ADD": ("add", None),
    "OP_SUB": ("sub", None),
    "OP_MUL": ("mul", None),
    "FUNC_MIN": ("min", None),
    "FUNC_PRT": ("print", None),
}


def _parse_string(tok):
    """Извлекает содержимое строки из обертки q(...)."""
    raw = str(tok)
    return raw[STRING_PREFIX_LEN:-STRING_SUFFIX_LEN]


def _token_to_expr_item(tok):
    """Преобразует токен Lark в элемент стекового вычислителя."""
    if tok.type == "NUMBER":
        return ("literal", int(str(tok)))
    if tok.type == "STRING":
        return ("literal", _parse_string(tok))
    if tok.type == "NAME":
        return ("name", str(tok))
    if tok.type in TOKEN_MAP:
        return TOKEN_MAP[tok.type]
    raise ConfigTranslationError(f"Неизвестный элемент выражения: {tok}")


class AstInterpreter:
    """Интерпретирует синтаксическое дерево Lark в структуры Python."""

    def __init__(self):
        """Инициализирует таблицу констант и вычислитель."""
        self.constants = {}
        self.evaluator = PostfixEvaluator(self.constants)

    def eval_tree(self, node):
        """Рекурсивно вычисляет узел дерева разбора Lark."""
        if isinstance(node, Token):
            return self._eval_token(node)
        if isinstance(node, Tree):
            return self._eval_rule(node)
        raise ConfigTranslationError(f"Неожиданный узел AST: {node}")

    def _eval_token(self, tok):
        """Преобразует листовой токен в значение Python."""
        if tok.type == "NUMBER":
            return int(str(tok))
        if tok.type == "STRING":
            return _parse_string(tok)
        raise ConfigTranslationError(f"Неожиданный токен: {tok}")

    def _eval_rule(self, tree):
        """Диспетчеризует обработку нетерминального правила."""
        rule = tree.data
        if rule == "start":
            return self._eval_start(tree.children)
        if rule == "set_const":
            name_tok, val_node = tree.children
            self.constants[str(name_tok)] = self.eval_tree(val_node)
            return None
        if rule in ("number", "string", "dictionary", "const_expr"):
            return self._eval_value_wrapper(rule, tree.children)
        if rule == "dict":
            return self._eval_dict(tree.children)
        raise ConfigTranslationError(f"Неизвестное правило: {rule}")

    def _eval_start(self, children):
        """Обрабатывает корневой узел программы."""
        for stmt in children[:-1]:
            self.eval_tree(stmt)
        return self.eval_tree(children[-1])

    def _eval_value_wrapper(self, rule, children):
        """Обрабатывает узлы значений и константных выражений."""
        if rule == "const_expr":
            inner_tokens = children[0].children
            items = [_token_to_expr_item(tok) for tok in inner_tokens]
            return self.evaluator.evaluate(items)
        return self.eval_tree(children[0])

    def _eval_dict(self, pairs):
        """Собирает словарь с проверкой уникальности ключей."""
        result = {}
        for pair_node in pairs:
            key_tok, val_node = pair_node.children
            key = str(key_tok)
            if key in result:
                raise ConfigTranslationError(f"Дубликат ключа: {key}")
            result[key] = self.eval_tree(val_node)
        return result


def build_xml_tree(parent, data):
    """Рекурсивно заполняет XML-дерево из словаря или примитива."""
    if isinstance(data, dict):
        for key, val in data.items():
            child = ET.SubElement(parent, key)
            build_xml_tree(child, val)
    else:
        parent.text = str(data)


def to_pretty_xml(data, root_tag="config"):
    """Сериализует данные Python в форматированный XML."""
    root = ET.Element(root_tag)
    build_xml_tree(root, data)
    raw_bytes = ET.tostring(root, encoding="utf-8")
    parsed = minidom.parseString(raw_bytes)
    return parsed.toprettyxml(indent="  ", encoding="utf-8").decode("utf-8")


def translate_config(text):
    """Транслирует исходный конфигурационный текст в строку XML."""
    parser = Lark(CONFIG_GRAMMAR, parser="lalr")
    try:
        tree = parser.parse(text)
        data = AstInterpreter().eval_tree(tree)
    except LarkError as err:
        raise ConfigTranslationError(f"Синтаксическая ошибка: {err}") from err
    return to_pretty_xml(data)
