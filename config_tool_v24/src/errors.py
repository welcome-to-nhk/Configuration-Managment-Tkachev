"""Исключения синтаксического и семантического анализа."""


class ConfigError(Exception):
    """Базовое исключение транслятора конфигурационного языка."""


class ConfigSyntaxError(ConfigError):
    """Ошибка лексического или синтаксического разбора входного текста."""

    def __init__(self, message: str, line: int, column: int) -> None:
        """Инициализирует ошибку с указанием строки и столбца."""
        self.line = line
        self.column = column
        loc = f"строка {line}, столбец {column}"
        super().__init__(f"Синтаксическая ошибка ({loc}): {message}")


class ConfigSemanticError(ConfigError):
    """Ошибка этапа трансляции при объявлении или вычислении констант."""

    def __init__(self, message: str) -> None:
        """Инициализирует семантическую ошибку."""
        super().__init__(f"Ошибка трансляции: {message}")
