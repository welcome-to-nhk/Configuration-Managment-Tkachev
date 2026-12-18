"""Вычислитель констант и транслятор AST в структуры данных Python."""

from copy import deepcopy
from typing import Any, Dict, List
import pyparsing as pp
from src.errors import ConfigSemanticError, ConfigSyntaxError
from src.grammar import (
    ArrayNode,
    ConstDecl,
    ConstRef,
    DictNode,
    ProgramNode,
    build_parser,
)

FIRST_INDEX = 0
NOT_FOUND = -1
LINE_OFFSET = 1


def _validate_unclosed_comment(source: str) -> None:
    """Проверяет наличие незакрытого многострочного комментария |# ... #|."""
    start = source.find("|#")
    while start != NOT_FOUND:
        end = source.find("#|", start + len("|#"))
        if end == NOT_FOUND:
            line = source.count("\n", FIRST_INDEX, start) + LINE_OFFSET
            last_nl = source.rfind("\n", FIRST_INDEX, start)
            col = start - last_nl
            raise ConfigSyntaxError(
                "Незакрытый многострочный комментарий '|#'", line, col
            )
        start = source.find("|#", end + len("#|"))


def _eval_node(node: Any, env: Dict[str, Any]) -> Any:
    """Рекурсивно вычисляет значение узла AST с подстановкой констант."""
    if isinstance(node, ConstRef):
        if node.name not in env:
            raise ConfigSemanticError(
                f"Неизвестная константа '{node.name}'"
            )
        return deepcopy(env[node.name])
    if isinstance(node, ArrayNode):
        return [_eval_node(elem, env) for elem in node.items]
    if isinstance(node, DictNode):
        return {k: _eval_node(v, env) for k, v in node.pairs}
    return node


def _register_declarations(
    declarations: List[ConstDecl],
) -> Dict[str, Any]:
    """Вычисляет и регистрирует все объявления констант global."""
    env: Dict[str, Any] = {}
    for decl in declarations:
        if decl.name in env:
            raise ConfigSemanticError(
                f"Повторное объявление константы '{decl.name}'"
            )
        env[decl.name] = _eval_node(decl.value, env)
    return env


def translate_text(source: str) -> Any:
    """Разбирает исходный текст конфигурации и возвращает объект Python."""
    _validate_unclosed_comment(source)
    parser = build_parser()
    try:
        parsed = parser.parseString(source, parseAll=True)
    except pp.ParseException as exc:
        raise ConfigSyntaxError(exc.msg, exc.lineno, exc.col) from exc

    program: ProgramNode = parsed[FIRST_INDEX]
    env = _register_declarations(program.declarations)
    return _eval_node(program.root_value, env)
