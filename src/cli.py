"""Точка входа CLI для транслятора конфигурационного языка."""

import argparse
import sys
from src.evaluator import ConfigTranslationError
from src.translator import translate_config


def parse_args(argv=None):
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в XML."
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Путь к выходному XML-файлу",
    )
    return parser.parse_args(argv)


def main(argv=None):
    """Читает конфигурацию из stdin и сохраняет XML в выходной файл."""
    args = parse_args(argv)
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    source_text = sys.stdin.read().lstrip("\ufeff")
    try:
        xml_result = translate_config(source_text)
        with open(args.output, "w", encoding="utf-8") as out_file:
            out_file.write(xml_result)
    except ConfigTranslationError as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        sys.exit(1)
    except OSError as err:
        print(f"Ошибка записи файла: {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
