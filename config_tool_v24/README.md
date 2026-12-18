# Транслятор учебного конфигурационного языка (Вариант №24)

## 1. Общее описание

Инструмент командной строки предназначен для трансляции текстов на учебном конфигурационном языке (вариант №24) в формат **JSON**. Входной текст считывается из стандартного потока ввода (`stdin`), а результирующий JSON сохраняется в файл, путь к которому передается через ключ командной строки `-o` / `--output`.

Для лексического и синтаксического анализа используется специализированная библиотека разбора парсер-комбинаторов **`pyparsing`**. При обнаружении лексических, синтаксических или семантических ошибок (например, обращение к необъявленной константе) программа выводит диагностическое сообщение в `stderr` и завершается с ненулевым кодом возврата.

### Поддерживаемый синтаксис (Вариант №24)

- **Многострочные комментарии:**
  ```text
  |#
  Текст комментария
  #|
  ```
- **Числа:** целые, с плавающей точкой и в экспоненциальной форме по регулярному выражению `-?(\d+|\d+\.\d*|\.\d+)([eE][-+]?\d+)?`.
- **Строки:** литералы вида `q(Это строка)`.
- **Имена:** идентификаторы из заглавных латинских букв `[A-Z]+`.
- **Массивы:** элементы, разделенные пробелами или переводами строк: `[ значение значение ... ]`.
- **Словари:** ассоциативные структуры вида:
  ```text
  @{
      ИМЯ = значение;
      ИМЯ = значение;
  }
  ```
- **Константы этапа трансляции:**
  - Объявление: `global ИМЯ = значение;`
  - Вычисление (подстановка): `$ИМЯ$`

---

## 2. Описание всех функций и настроек

### Структура проекта

- `src/grammar.py` — описание грамматики учебного конфигурационного языка на базе `pyparsing` (`build_parser`), узлы AST (`ProgramNode`, `ConstDecl`, `DictNode`, `ConstRef`) и обработчики токенов.
- `src/evaluator.py` — проверка незакрытых многострочных комментариев (`_validate_unclosed_comment`), регистрация констант (`_register_declarations`), рекурсивное вычисление значений с глубоким копированием (`_eval_node`) и главная функция трансляции `translate_text`.
- `src/errors.py` — иерархия исключений (`ConfigError`, `ConfigSyntaxError`, `ConfigSemanticError`) с указанием номера строки и столбца при синтаксических ошибках.
- `src/cli.py` — разбор аргументов командной строки (`parse_args`), сериализация в JSON (`translate_to_json`) и точка входа приложения (`main`).
- `tests/` — набор модульных и интеграционных тестов (`unittest`), покрывающий все конструкции языка, вложенность и обработку ошибок.
- `examples/` — примеры конфигураций из двух различных предметных областей.

### Параметры командной строки

| Ключ | Обязательный | Описание |
| :--- | :---: | :--- |
| `-o`, `--output <путь>` | Да | Путь к выходному файлу, в который будет записан результат в формате JSON (кодировка UTF-8). |
| `-h`, `--help` | Нет | Вывод справки по использованию утилиты. |

---

## 3. Описание команд для сборки проекта и запуска тестов

### Установка зависимостей

```bash
pip install -r requirements.txt
```
или через `Makefile`:
```bash
make install
```

### Запуск транслятора

**Linux / macOS:**
```bash
./run.sh -o output.json < examples/web_server.cfg
```

**Windows (`cmd`):**
```cmd
run.bat -o output.json < examples\web_server.cfg
```

**Универсальный запуск через Python:**
```bash
python -m src.cli -o output.json < examples/web_server.cfg
```

### Запуск тестов

```bash
python -m unittest discover -s tests -v
```
или через `Makefile`:
```bash
make test
```

---

## 4. Примеры использования

### Пример 1. Конфигурация веб-сервера и кластера БД (`examples/web_server.cfg`)

**Входной файл:**
```text
|#
Конфигурация веб-сервера и пула подключений к БД
Предметная область: веб-инфраструктура и бэкенд
#|

global DEFAULTPORT = 8080;
global TIMEOUT = 1.5e+1;
global ALLOWEDHOSTS = [ q(api.example.com) q(admin.example.com) ];
global DBCLUSTER = @{
    HOST = q(db-primary.internal);
    PORT = 5432;
    POOLSIZE = 32;
};

@{
    SERVICE = q(gateway);
    PORT = $DEFAULTPORT$;
    READTIMEOUT = $TIMEOUT$;
    RETRYFACTOR = .25;
    HOSTS = $ALLOWEDHOSTS$;
    DATABASE = $DBCLUSTER$;
    WORKERS = [
        @{ NAME = q(worker-alpha); WEIGHT = 10; }
        @{ NAME = q(worker-beta); WEIGHT = 20; }
    ];
}
```

**Команда запуска:**
```bash
python -m src.cli -o web_server.json < examples/web_server.cfg
```

**Выходной JSON (`web_server.json`):**
```json
{
  "SERVICE": "gateway",
  "PORT": 8080,
  "READTIMEOUT": 15.0,
  "RETRYFACTOR": 0.25,
  "HOSTS": [
    "api.example.com",
    "admin.example.com"
  ],
  "DATABASE": {
    "HOST": "db-primary.internal",
    "PORT": 5432,
    "POOLSIZE": 32
  },
  "WORKERS": [
    {
      "NAME": "worker-alpha",
      "WEIGHT": 10
    },
    {
      "NAME": "worker-beta",
      "WEIGHT": 20
    }
  ]
}
```

### Пример 2. Конфигурация игрового движка (`examples/game_engine.cfg`)

**Входной файл:**
```text
|#
Конфигурация игрового движка и физической симуляции
Предметная область: разработка компьютерных игр
#|

global GRAVITY = -9.81;
global TIMESTEP = 1.666e-2;
global SPAWNPOINT = [ 0. 12.5 -4.0 ];
global BASESTATS = @{
    HEALTH = 100;
    SPEED = 5.5;
};

@{
    TITLE = q(Cyber Odyssey);
    GRAVITY = $GRAVITY$;
    FIXEDDELTA = $TIMESTEP$;
    PLAYER = @{
        SPAWN = $SPAWNPOINT$;
        STATS = $BASESTATS$;
        INVENTORY = [ q(plasma_cutter) q(medkit) q(keycard) ];
    };
    LEVELS = [ 1 2 3 4 ];
}
```

**Команда запуска:**
```bash
python -m src.cli -o game_engine.json < examples/game_engine.cfg
```

**Выходной JSON (`game_engine.json`):**
```json
{
  "TITLE": "Cyber Odyssey",
  "GRAVITY": -9.81,
  "FIXEDDELTA": 0.01666,
  "PLAYER": {
    "SPAWN": [
      0.0,
      12.5,
      -4.0
    ],
    "STATS": {
      "HEALTH": 100,
      "SPEED": 5.5
    },
    "INVENTORY": [
      "plasma_cutter",
      "medkit",
      "keycard"
    ]
  },
  "LEVELS": [
    1,
    2,
    3,
    4
  ]
}
```
