import hashlib
import math
import re

# Регулярка для нормального имени пользователя.
# Только латиница, цифры и подчёркивание, длина 3-32.
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,32}$")

# Регулярка для поиска подозрительных фрагментов.
# Используется только для аудита, не как главная защита.
SUSPICIOUS_RE = re.compile(
    r"(?i)("
    r"\bunion\b|"
    r"\bselect\b|"
    r"\binsert\b|"
    r"\bupdate\b|"
    r"\bdelete\b|"
    r"\bdrop\b|"
    r"\balter\b|"
    r"\bcreate\b|"
    r"--|"
    r";"
    r")"
)


def hash_password(password: str) -> str:
    """
    Хэширует пароль через SHA-256.

    ВАЖНО: для учебного демо это нормально,
    но в продакшене лучше использовать bcrypt/argon2/PBKDF2.
    """
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def valid_username(username: str) -> bool:
    """
    Проверяет, что имя пользователя похоже на нормальный логин.
    """
    return isinstance(username, str) and bool(USERNAME_RE.match(username))


def valid_text_length(text: str, max_len: int = 200) -> bool:
    """
    Проверяет, что строка не слишком длинная.
    """
    return isinstance(text, str) and len(text) <= max_len


def escape_like(value: str) -> str:
    """
    Экранирует спецсимволы для LIKE.
    Используем символ '!' как ESCAPE.
    """
    return (
        value.replace("!", "!!")
        .replace("%", "!%")
        .replace("_", "!_")
    )


def to_int_id(value):
    """
    Пытается превратить значение в положительный integer id.
    Если не получилось — возвращает None.
    """
    try:
        value = int(value)
    except (TypeError, ValueError):
        return None

    if value <= 0:
        return None

    return value


def to_float_price(value):
    """
    Пытается превратить значение в неотрицательную цену.
    Если не получилось — возвращает None.
    """
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(value):
        return None

    if value < 0:
        return None

    if value > 1_000_000_000:
        return None

    return value


def allowed_sort(value: str, allowed: set):
    """
    Белый список для сортировки.
    Если значение не в списке — вернём None.
    """
    if value in allowed:
        return value
    return None


def is_suspicious(text: str) -> bool:
    """
    Ищет подозрительные SQL-фрагменты.
    Это не защита, а повод записать событие в аудит.
    """
    if not isinstance(text, str):
        return False

    return bool(SUSPICIOUS_RE.search(text))


def mask_text(text: str, visible_chars: int = 1) -> str:
    """
    Простое маскирование текста.
    Например: 'admin' -> 'a****'
    """
    if not text:
        return "***"

    text = str(text)

    if visible_chars <= 0:
        return "*" * len(text)

    return text[:visible_chars] + "*" * max(0, len(text) - visible_chars)