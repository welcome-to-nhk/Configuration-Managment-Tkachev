"""Интерфейс командной строки транслятора конфигурационного языка."""

import argparse
import json
from pathlib import Path
import sys
from typing import Sequence
from src.errors import ConfigError
from src.evaluator import translate_text

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
JSON_INDENT = 2


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="config-v24",
        description="Транслятор учебного конфигурационного языка в JSON.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Путь к выходному JSON-файлу.",
    )
    return parser.parse_args(argv)


def translate_to_json(source: str) -> str:
    """Преобразует текст конфигурации в отформатированную строку JSON."""
    data = translate_text(source)
    return json.dumps(data, ensure_ascii=False, indent=JSON_INDENT) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    """Точка входа CLI: читает stdin и записывает JSON в выходной файл."""
    args = parse_args(argv)
    source = sys.stdin.read()
    try:
        rendered = translate_to_json(source)
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(rendered, encoding="utf-8")
    except (ConfigError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_FAILURE
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
