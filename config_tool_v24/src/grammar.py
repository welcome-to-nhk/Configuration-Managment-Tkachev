"""Специализированная грамматика учебного конфигурационного языка."""

from dataclasses import dataclass
from typing import Any, List, Tuple
import pyparsing as pp


@dataclass(frozen=True)
class ConstRef:
    """Узел AST для ссылки на константу вида $ИМЯ$."""

    name: str


@dataclass(frozen=True)
class ArrayNode:
    """Узел AST для массива [ ... ]."""

    items: List[Any]


@dataclass(frozen=True)
class DictNode:
    """Узел AST для словаря @{ ... }."""

    pairs: List[Tuple[str, Any]]


@dataclass(frozen=True)
class ConstDecl:
    """Узел AST для объявления константы global ИМЯ = значение;."""

    name: str
    value: Any


@dataclass(frozen=True)
class ProgramNode:
    """Корневой узел AST, содержащий объявления констант и значение."""

    declarations: List[ConstDecl]
    root_value: Any


def _parse_number(tokens: pp.ParseResults) -> int | float:
    """Преобразует строковый токен числа в int или float."""
    raw = tokens[0]
    has_float_marker = any(ch in raw for ch in (".", "e", "E"))
    return float(raw) if has_float_marker else int(raw)


def _parse_string(tokens: pp.ParseResults) -> str:
    """Извлекает содержимое строкового литерала q(...)."""
    raw = tokens[0]
    prefix_len = 2
    suffix_len = -1
    return raw[prefix_len:suffix_len]


def _parse_array(tokens: pp.ParseResults) -> ArrayNode:
    """Преобразует элементы массива в узел ArrayNode."""
    return ArrayNode(items=list(tokens[0]))


def _parse_dict(tokens: pp.ParseResults) -> DictNode:
    """Преобразует пары ключ-значение словаря в узел DictNode."""
    pairs = [(pair[0], pair[1]) for pair in tokens[0]]
    return DictNode(pairs=pairs)


def _parse_const_ref(tokens: pp.ParseResults) -> ConstRef:
    """Создает узел ссылки на константу."""
    return ConstRef(name=tokens[0])


def _parse_const_decl(tokens: pp.ParseResults) -> ConstDecl:
    """Создает узел объявления константы."""
    return ConstDecl(name=tokens[0], value=tokens[1])


def _parse_program(tokens: pp.ParseResults) -> ProgramNode:
    """Формирует корневой узел программы."""
    decls = list(tokens[0])
    root_val = tokens[1]
    return ProgramNode(declarations=decls, root_value=root_val)


def _build_atoms(
    name: pp.ParserElement,
) -> Tuple[pp.ParserElement, pp.ParserElement, pp.ParserElement]:
    """Создает парсеры чисел, строк и ссылок на константы."""
    num_re = r"-?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?"
    number = pp.Regex(num_re).setName("число")
    number.setParseAction(_parse_number)

    string_lit = pp.Regex(r"q\([^)]*\)").setName("строка q(...)")
    string_lit.setParseAction(_parse_string)

    const_ref = (
        pp.Suppress("$") + name + pp.Suppress("$")
    ).setName("вычисление константы $ИМЯ$")
    const_ref.setParseAction(_parse_const_ref)
    return number, string_lit, const_ref


def build_parser() -> pp.ParserElement:
    """Строит и возвращает парсер конфигурационного языка на pyparsing."""
    comment = pp.Regex(r"\|#.*?#\|", flags=pp.re.DOTALL)
    name = pp.Regex(r"[A-Z]+").setName("имя [A-Z]+")
    number, string_lit, const_ref = _build_atoms(name)

    value = pp.Forward()
    array_items = pp.Group(pp.ZeroOrMore(value))
    array_lit = (
        pp.Suppress("[") + array_items + pp.Suppress("]")
    ).setName("массив [...]")
    array_lit.setParseAction(_parse_array)

    dict_entry = pp.Group(name + pp.Suppress("=") + value + pp.Suppress(";"))
    dict_lit = (
        pp.Suppress("@{")
        + pp.Group(pp.ZeroOrMore(dict_entry))
        + pp.Suppress("}")
    ).setName("словарь @{...}")
    dict_lit.setParseAction(_parse_dict)

    value <<= (dict_lit | array_lit | string_lit | number | const_ref)
    const_decl = (
        pp.Suppress(pp.Keyword("global"))
        + name
        + pp.Suppress("=")
        + value
        + pp.Suppress(";")
    ).setName("объявление global ИМЯ = значение;")
    const_decl.setParseAction(_parse_const_decl)

    program = pp.Group(pp.ZeroOrMore(const_decl)) + value + pp.StringEnd()
    program.setParseAction(_parse_program)
    program.ignore(comment)
    return program
