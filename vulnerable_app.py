import argparse
import json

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
    УЯЗВИМЫЙ вход.

    Здесь используется f-строка, поэтому в username можно
    подставить SQL-инъекцию.
    """
    password_hash = security.hash_password(password)

    query = f"SELECT id, username, role FROM users WHERE username = '{username}' AND password_hash = '{password_hash}'"

    conn = db.get_connection()

    try:
        row = conn.execute(query).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def search_products(name: str):
    """
    УЯЗВИМЫЙ поиск товаров.

    Здесь можно сделать UNION-инъекцию и вытащить данные
    из других таблиц.
    """
    query = f"""
        SELECT id, name, price
        FROM products
        WHERE name LIKE '%{name}%'
    """

    conn = db.get_connection()

    try:
        rows = conn.execute(query).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_user_by_id(user_id):
    """
    УЯЗВИМЫЙ запрос пользователя по id.

    id не проверяется, поэтому сюда можно подставить SQL.
    """
    query = f"""
        SELECT id, username, email, role
        FROM users
        WHERE id = {user_id}
    """

    conn = db.get_connection()

    try:
        row = conn.execute(query).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_product_price(product_id, price):
    """
    УЯЗВИМОЕ обновление цены.

    Если передать вместо цены что-то вроде:
        0 WHERE 1 --
    то можно обновить цену сразу у всех товаров.
    """
    query = f"UPDATE products SET price = {price} WHERE id = {product_id}"

    conn = db.get_connection()

    try:
        cursor = conn.execute(query)
        conn.commit()
        return cursor.rowcount
    finally:
        conn.close()


def list_products(sort: str = "id"):
    """
    УЯЗВИМАЯ сортировка.

    Параметр подставляется прямо в ORDER BY.
    """
    query = f"""
        SELECT id, name, price
        FROM products
        ORDER BY {sort}
    """

    conn = db.get_connection()

    try:
        rows = conn.execute(query).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(
        description="Уязвимое приложение для демонстрации SQL-инъекций."
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    parser_login = subparsers.add_parser(
        "login",
        help="Уязвимый вход",
    )
    parser_login.add_argument("--username", required=True)
    parser_login.add_argument("--password", required=True)

    parser_search = subparsers.add_parser(
        "search",
        help="Уязвимый поиск товаров",
    )
    parser_search.add_argument("--name", required=True)

    parser_user = subparsers.add_parser(
        "user",
        help="Уязвимый запрос пользователя по id",
    )
    parser_user.add_argument("--id", required=True)

    parser_update = subparsers.add_parser(
        "update-price",
        help="Уязвимое обновление цены",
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
        help="Поле для сортировки",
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

    except Exception as error:
        print(f"[ERROR] {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()