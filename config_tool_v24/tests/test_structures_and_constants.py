"""Тесты массивов, словарей, вложенности и констант трансляции."""

import unittest
from src.evaluator import translate_text


class TestStructuresAndConstants(unittest.TestCase):
    """Проверка составных конструкций и механизма констант."""

    def test_arrays_and_nested_arrays(self) -> None:
        """Проверяет одномерные, пустые и вложенные массивы."""
        self.assertEqual(translate_text("[]"), [])
        src = "[ 1 q(two) [ 3.5 -4 ] ]"
        self.assertEqual(translate_text(src), [1, "two", [3.5, -4]])

    def test_dicts_and_nested_structures(self) -> None:
        """Проверяет словари со всеми типами вложенных значений."""
        src = """
        @{
            EMPTY = @{};
            NUM = 10;
            TEXT = q(ok);
            ARR = [ @{ ID = 1; } @{ ID = 2; } ];
        }
        """
        expected = {
            "EMPTY": {},
            "NUM": 10,
            "TEXT": "ok",
            "ARR": [{"ID": 1}, {"ID": 2}],
        }
        self.assertEqual(translate_text(src), expected)

    def test_constants_declaration_and_substitution(self) -> None:
        """Проверяет объявление global и подстановку $ИМЯ$."""
        src = """
        global PORT = 9000;
        global HOST = q(localhost);
        global ENDPOINT = @{
            ADDR = $HOST$;
            NUM = $PORT$;
        };
        @{
            SERVER = $ENDPOINT$;
            PORTS = [ $PORT$ 9001 ];
        }
        """
        expected = {
            "SERVER": {"ADDR": "localhost", "NUM": 9000},
            "PORTS": [9000, 9001],
        }
        self.assertEqual(translate_text(src), expected)

    def test_constant_isolation_on_mutation(self) -> None:
        """Проверяет независимость копий при повторной подстановке."""
        src = """
        global ITEM = @{ VAL = 1; };
        [ $ITEM$ $ITEM$ ]
        """
        res = translate_text(src)
        res[0]["VAL"] = 99
        self.assertEqual(res[1]["VAL"], 1)


if __name__ == "__main__":
    unittest.main()
