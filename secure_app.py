import argparse
import json

import audit
import db
import security


def to_json(obj):
    """
    Красиво печатает результат в JSON.
    """
    return json.dumps(
        obj,
        ensure_ascii=False,
        indent=2,
        default=str,
    )


def login(username: str, password: str):
    """
    Безопасный вход.

    Защита:
    1. Параметризованный запрос.
    2. Проверка формата username.
    3. Аудит неудачных и подозрительных попыток.
    """
    conn = db.get_connection()

    try:
        if not security.valid_username(username):
            audit.log_event(
                conn,
                actor=username,
                action="login_blocked",
                table_name="users",
                details="invalid username format",
            )
            conn.commit()
            return None

        password_hash = security.hash_password(password)

        row = conn.execute(
            """
            SELECT id, username, role
            FROM users
            WHERE username = ?
              AND password_hash = ?
            """,
            (username, password_hash),
        ).fetchone()

        if row:
            audit.log_event(
                conn,
                actor=username,
                action="login_success",
                table_name="users",
                record_id=row["id"],
            )
            conn.commit()
            return dict(row)

        audit.log_event(
            conn,
            actor=username,
            action="login_failed",
            table_name="users",
            details="bad username or password",
        )
        conn.commit()
        return None

    finally:
        conn.close()


def search_products(name: str, limit: int = 50):
    """
    Безопасный поиск товаров.

    Защита:
    1. Параметризованный запрос.
    2. Экранирование символов для LIKE.
    3. Ограничение длины.
    4. Аудит подозрительных запросов.
    """
    conn = db.get_connection()

    try:
        if not security.valid_text_length(name, max_len=200):
            audit.log_event(
                conn,
                actor="secure_app",
                action="search_blocked",
                table_name="products",
                details="search text too long",
            )
            conn.commit()
            return []

        if security.is_suspicious(name):
            audit.log_event(
                conn,
                actor="secure_app",
                action="search_suspicious",
                table_name="products",
                details=name[:500],
            )
            conn.commit()

        safe_name = security.escape_like(name)
        pattern = f"%{safe_name}%"

        rows = conn.execute(
            """
            SELECT id, name, price
            FROM products
            WHERE name LIKE ? ESCAPE '!'
            LIMIT ?
            """,
            (pattern, limit),
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_user_by_id(user_id):
    """
    Безопасный запрос пользователя по id.

    Защита:
    1. Проверка, что id — положительное число.
    2. Параметризованный запрос.
    """
    conn = db.get_connection()

    try:
        user_id = security.to_int_id(user_id)

        if user_id is None:
            audit.log_event(
                conn,
                actor="secure_app",
                action="get_user_blocked",
                table_name="users",
                details="invalid user id",
            )
            conn.commit()
            return None

        row = conn.execute(
            """
            SELECT id, username, email, role
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


def update_product_price(product_id, price):
    """
    Безопасное обновление цены.

    Защита:
    1. Проверка product_id.
    2. Проверка цены.
    3. Параметризованный запрос.
    4. Аудит.
    """
    conn = db.get_connection()

    try:
        product_id_int = security.to_int_id(product_id)
        price_float = security.to_float_price(price)

        if product_id_int is None or price_float is None:
            audit.log_event(
                conn,
                actor="secure_app",
                action="update_price_blocked",
                table_name="products",
                details=f"product_id={product_id}, price={price}",
            )
            conn.commit()
            return 0

        cursor = conn.execute(
            """
            UPDATE products
            SET price = ?
            WHERE id = ?
            """,
            (price_float, product_id_int),
        )

        audit.log_event(
            conn,
            actor="secure_app",
            action="update_price",
            table_name="products",
            record_id=product_id_int,
            details=f"new_price={price_float}",
        )

        conn.commit()

        return cursor.rowcount

    finally:
        conn.close()


def list_products(sort: str = "id"):
    """
    Безопасный список товаров.

    Защита:
    1. Белый список полей для сортировки.
    2. SQL-запрос формируется только после проверки.
    """
    allowed_sort_fields = {"id", "name", "price"}

    conn = db.get_connection()

    try:
        sort = security.allowed_sort(sort, allowed_sort_fields)

        if sort is None:
            audit.log_event(
                conn,
                actor="secure_app",
                action="list_products_blocked",
                table_name="products",
                details="invalid sort field",
            )
            conn.commit()
            sort = "id"

        rows = conn.execute(
            f"""
            SELECT id, name, price
            FROM products
            ORDER BY {sort}
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_ml_features_public():
    """
    Получаем обезличенные признаки для ML через VIEW.

    Открываем базу только для чтения.
    """
    conn = db.get_connection(read_only=True)

    try:
        rows = conn.execute(
            """
            SELECT
                pseudo_user,
                feature_name,
                feature_value,
                updated_at
            FROM v_ml_features_public
            ORDER BY pseudo_user, feature_name
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(
        description="Защищённое приложение с параметризованными запросами."
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    parser_login = subparsers.add_parser(
        "login",
        help="Безопасный вход",
    )
    parser_login.add_argument("--username", required=True)
    parser_login.add_argument("--password", required=True)

    parser_search = subparsers.add_parser(
        "search",
        help="Безопасный поиск товаров",
    )
    parser_search.add_argument("--name", required=True)

    parser_user = subparsers.add_parser(
        "user",
        help="Безопасный запрос пользователя по id",
    )
    parser_user.add_argument("--id", required=True)

    parser_update = subparsers.add_parser(
        "update-price",
        help="Безопасное обновление цены",
    )
    parser_update.add_argument("--product-id", required=True)
    parser_update.add_argument("--price", required=True)

    parser_list = subparsers.add_parser(
        "list",
        help="Список товаров",
    )
    parser_list.add_argument(
        "--sort",
        default="id",
        help="Поле для сортировки: id, name, price",
    )

    subparsers.add_parser(
        "ml-features",
        help="Показать обезличенные ML-признаки",
    )

    args = parser.parse_args()

    try:
        if args.command == "login":
            result = login(args.username, args.password)
            print(to_json(result))

        elif args.command == "search":
            result = search_products(args.name)
            print(to_json(result))

        elif args.command == "user":
            result = get_user_by_id(args.id)
            print(to_json(result))

        elif args.command == "update-price":
            updated = update_product_price(args.product_id, args.price)
            print(f"Обновлено строк: {updated}")

        elif args.command == "list":
            result = list_products(args.sort)
            print(to_json(result))

        elif args.command == "ml-features":
            result = get_ml_features_public()
            print(to_json(result))

    except Exception as error:
        print(f"[ERROR] {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()