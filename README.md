# db-security-demo17
Мини проект по БД параметризованные запросы vs SQL-инъекция на Python + SQLite

# Демо: параметризованные запросы vs SQL-инъекция на Python + SQLite

Проект по безопасности баз данных.
Тема: «Демо: параметризованные запросы vs SQL-инъекция на Python + SQLite/PostgreSQL».
Используется SQLite.

## Предметная область

Учебный интернет-магазин с элементами данных для ML:
пользователи, товары, заказы, признаки пользователей для ML, журнал аудита.

## Что демонстрируется

### Уязвимое приложение

1. Вход без пароля через инъекцию: `admin' --`
2. UNION-инъекция в поиске: `xyz%' UNION SELECT id, username, password_hash FROM users --`
3. Массовое обновление цены: `0 WHERE 1 --`

### Защищённое приложение

1. Параметризованные запросы (`?` вместо f-строк).
2. Валидация имени пользователя.
3. Проверка числовых параметров.
4. Экранирование для LIKE.
5. Белый список для ORDER BY.
6. Аудит подозрительных действий.

## Установка (Arch Linux)

```bash
sudo pacman -S --needed python sqlite
```

## Запуск

```bash
python db.py init --force
python attack_demo.py
python test_protection.py
```

Или всё сразу:

```bash
./demo.sh
```

## Тестовые пользователи

| Логин    | Пароль      | Роль       |
|----------|-------------|------------|
| admin    | admin123    | admin      |
| customer | customer123 | customer   |
| analyst  | analyst123  | ml_analyst |

## Примеры команд

```bash
python vulnerable_app.py login --username "admin' --" --password wrong
python secure_app.py login --username "admin' --" --password wrong
sqlite3 demo.db "SELECT * FROM audit_log ORDER BY id DESC LIMIT 10;"
sqlite3 demo.db "SELECT * FROM v_ml_features_public;"
```
