"""Тесты обработки синтаксических/семантических ошибок и работы CLI."""

import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from src.cli import EXIT_FAILURE, EXIT_SUCCESS, main
from src.errors import ConfigSemanticError, ConfigSyntaxError
from src.evaluator import translate_text


class TestErrorsAndCli(unittest.TestCase):
    """Проверка диагностики ошибок и интеграционной работы через CLI."""

    def test_invalid_identifier_lowercase(self) -> None:
        """Проверяет отклонение имен со строчными буквами."""
        with self.assertRaises(ConfigSyntaxError):
            translate_text("@{ badName = 1; }")

    def test_missing_semicolon_in_dict(self) -> None:
        """Проверяет ошибку при отсутствии точки с запятой в словаре."""
        with self.assertRaises(ConfigSyntaxError):
            translate_text("@{ KEY = 1 }")

    def test_unclosed_multiline_comment(self) -> None:
        """Проверяет ошибку при незакрытом комментарии |#."""
        with self.assertRaises(ConfigSyntaxError):
            translate_text("|# незакрытый комментарий\n@{ A = 1; }")

    def test_undefined_and_duplicate_constants(self) -> None:
        """Проверяет ошибки неизвестной и дублирующейся константы."""
        with self.assertRaises(ConfigSemanticError):
            translate_text("@{ X = $MISSING$; }")
        with self.assertRaises(ConfigSemanticError):
            translate_text("global A = 1; global A = 2; $A$")

    def test_cli_execution_and_examples(self) -> None:
        """Проверяет сквозную трансляцию примеров через CLI в JSON-файл."""
        examples_dir = Path("examples")
        for cfg_name in ("web_server.cfg", "game_engine.cfg"):
            source = (examples_dir / cfg_name).read_text(encoding="utf-8")
            with tempfile.TemporaryDirectory() as tmp:
                out_file = Path(tmp) / "result.json"
                proc = subprocess.run(
                    [sys.executable, "-m", "src.cli", "-o", str(out_file)],
                    input=source,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, EXIT_SUCCESS)
                loaded = json.loads(out_file.read_text(encoding="utf-8"))
                self.assertIsInstance(loaded, dict)

    def test_cli_returns_nonzero_on_syntax_error(self) -> None:
        """Проверяет возврат кода ошибки CLI при невалидном вводе."""
        with tempfile.TemporaryDirectory() as tmp:
            out_file = Path(tmp) / "fail.json"
            old_stdin = sys.stdin
            try:
                sys.stdin = io.StringIO("@{ BROKEN = ; }")
                code = main(["-o", str(out_file)])
            finally:
                sys.stdin = old_stdin
            self.assertEqual(code, EXIT_FAILURE)


if __name__ == "__main__":
    unittest.main()
