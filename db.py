import sqlite3

import config
import security


def get_connection(read_only: bool = False):
    """
    Возвращает соединение с SQLite.

    read_only=True открывает базу только для чтения.
    Это можно использовать для аналитики/ML-выгрузок.
    """
    if read_only:
        conn = sqlite3.connect(
            f"file:{config.DB_PATH}?mode=ro",
            uri=True,
            timeout=5,
        )
    else:
        conn = sqlite3.connect(
            config.DB_PATH,
            timeout=5,
        )

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db(force: bool = False):
    """
    Создаёт базу данных, таблицы, VIEW и тестовые данные.

    Если force=True, старый файл базы будет удалён.
    """
    if force and config.DB_PATH.exists():
        config.DB_PATH.unlink()

    conn = get_connection()

    schema_path = config.SQL_DIR / "schema.sql"
    views_path = config.SQL_DIR / "views.sql"

    schema_sql = schema_path.read_text(encoding="utf-8")
    conn.executescript(schema_sql)

    if views_path.exists():
        views_sql = views_path.read_text(encoding="utf-8")
        conn.executescript(views_sql)

    seed(conn)

    conn.commit()
    conn.close()

    print(f"[OK] База данных создана/обновлена: {config.DB_PATH}")


def seed(conn):
    """
    Заполняет базу тестовыми данными.
    """
    users_count = conn.execute(
        "SELECT COUNT(*) AS c FROM users"
    ).fetchone()["c"]

    if users_count == 0:
        users = [
            ("admin", "admin123", "admin@example.com", "admin"),
            ("customer", "customer123", "customer@example.com", "customer"),
            ("analyst", "analyst123", "analyst@example.com", "ml_analyst"),
        ]

        for username, password, email, role in users:
            conn.execute(
                """
                INSERT INTO users (
                    username,
                    password_hash,
                    email,
                    role
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    username,
                    security.hash_password(password),
                    email,
                    role,
                ),
            )

    products_count = conn.execute(
        "SELECT COUNT(*) AS c FROM products"
    ).fetchone()["c"]

    if products_count == 0:
        products = [
            ("Laptop", "Учебный ноутбук", 55000.0, 3),
            ("Mouse", "Компьютерная мышь", 1200.0, 10),
            ("Keyboard", "Механическая клавиатура", 2500.0, 7),
            ("GPU RTX 4090", "Видеокарта для ML", 180000.0, 1),
        ]

        for name, description, price, stock in products:
            conn.execute(
                """
                INSERT INTO products (
                    name,
                    description,
                    price,
                    stock
                )
                VALUES (?, ?, ?, ?)
                """,
                (name, description, price, stock),
            )

    orders_count = conn.execute(
        "SELECT COUNT(*) AS c FROM orders"
    ).fetchone()["c"]

    if orders_count == 0:
        customer_id = conn.execute(
            "SELECT id FROM users WHERE username = 'customer'"
        ).fetchone()["id"]

        mouse_id = conn.execute(
            "SELECT id FROM products WHERE name = 'Mouse'"
        ).fetchone()["id"]

        keyboard_id = conn.execute(
            "SELECT id FROM products WHERE name = 'Keyboard'"
        ).fetchone()["id"]

        conn.execute(
            """
            INSERT INTO orders (
                user_id,
                product_id,
                quantity
            )
            VALUES (?, ?, ?)
            """,
            (customer_id, mouse_id, 2),
        )

        conn.execute(
            """
            INSERT INTO orders (
                user_id,
                product_id,
                quantity
            )
            VALUES (?, ?, ?)
            """,
            (customer_id, keyboard_id, 1),
        )

    features_count = conn.execute(
        "SELECT COUNT(*) AS c FROM ml_features"
    ).fetchone()["c"]

    if features_count == 0:
        customer_id = conn.execute(
            "SELECT id FROM users WHERE username = 'customer'"
        ).fetchone()["id"]

        analyst_id = conn.execute(
            "SELECT id FROM users WHERE username = 'analyst'"
        ).fetchone()["id"]

        features = [
            (customer_id, "orders_count", 2.0),
            (customer_id, "avg_order_price", 2450.0),
            (analyst_id, "ml_access_level", 1.0),
        ]

        for user_id, feature_name, feature_value in features:
            conn.execute(
                """
                INSERT INTO ml_features (
                    user_id,
                    feature_name,
                    feature_value
                )
                VALUES (?, ?, ?)
                """,
                (user_id, feature_name, feature_value),
            )


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "init":
        init_db(force="--force" in sys.argv)
    else:
        print("Использование:")
        print("python db.py init")
        print("python db.py init --force")