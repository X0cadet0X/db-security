import json

import db
import secure_app
import vulnerable_app


def banner(title: str):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def print_obj(obj):
    print(
        json.dumps(
            obj,
            ensure_ascii=False,
            indent=2,
            default=str,
        )
    )


def show_products():
    conn = db.get_connection()

    try:
        rows = conn.execute(
            """
            SELECT id, name, price
            FROM products
            ORDER BY id
            """
        ).fetchall()

        print_obj([dict(row) for row in rows])

    finally:
        conn.close()


def show_audit(limit: int = 20):
    conn = db.get_connection()

    try:
        rows = conn.execute(
            """
            SELECT
                id,
                ts,
                actor,
                action,
                table_name,
                record_id,
                details
            FROM audit_log
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        print_obj([dict(row) for row in rows])

    finally:
        conn.close()


def main():
    banner("Шаг 1. Создаём чистую базу данных")
    db.init_db(force=True)

    banner("Шаг 2. Исходные товары")
    show_products()

    banner("Шаг 3. Уязвимое приложение: обычный вход")
    result = vulnerable_app.login("customer", "customer123")
    print_obj(result)

    banner("Шаг 4. Уязвимое приложение: SQL-инъекция при входе")
    payload_username = "admin' --"
    print(f"Payload username: {payload_username}")
    print("Password: любой")

    result = vulnerable_app.login(payload_username, "wrong_password")
    print_obj(result)

    banner("Шаг 5. Уязвимое приложение: обычный поиск товара")
    result = vulnerable_app.search_products("Mouse")
    print_obj(result)

    banner("Шаг 6. Уязвимое приложение: UNION-инъекция в поиске")
    payload_search = (
        "xyz%' UNION SELECT id, username, password_hash "
        "FROM users --"
    )
    print(f"Payload search: {payload_search}")

    result = vulnerable_app.search_products(payload_search)
    print_obj(result)

    banner("Шаг 7. Уязвимое приложение: обновление цены")
    print("Цена ДО атаки:")
    show_products()

    payload_price = "0 WHERE 1 --"
    print(f"Payload price: {payload_price}")

    updated = vulnerable_app.update_product_price(
        product_id=1,
        price=payload_price,
    )

    print(f"Обновлено строк: {updated}")

    print("Цена ПОСЛЕ атаки:")
    show_products()

    banner("Шаг 8. Сбрасываем базу перед безопасной демонстрацией")
    db.init_db(force=True)
    show_products()

    banner("Шаг 9. Защищённое приложение: обычный вход")
    result = secure_app.login("customer", "customer123")
    print_obj(result)

    banner("Шаг 10. Защищённое приложение: попытка входа через инъекцию")
    payload_username = "admin' --"
    print(f"Payload username: {payload_username}")

    result = secure_app.login(payload_username, "wrong_password")
    print_obj(result)

    banner("Шаг 11. Защищённое приложение: обычный поиск")
    result = secure_app.search_products("Mouse")
    print_obj(result)

    banner("Шаг 12. Защищённое приложение: попытка UNION-инъекции")
    payload_search = (
        "xyz%' UNION SELECT id, username, password_hash "
        "FROM users --"
    )
    print(f"Payload search: {payload_search}")

    result = secure_app.search_products(payload_search)
    print_obj(result)

    banner("Шаг 13. Защищённое приложение: попытка массово обновить цену")
    print("Цена ДО атаки:")
    show_products()

    payload_price = "0 WHERE 1 --"
    print(f"Payload price: {payload_price}")

    updated = secure_app.update_product_price(
        product_id=1,
        price=payload_price,
    )

    print(f"Обновлено строк: {updated}")

    print("Цена ПОСЛЕ попытки атаки:")
    show_products()

    banner("Шаг 14. Защищённое приложение: нормальное обновление цены")
    updated = secure_app.update_product_price(
        product_id=2,
        price=999,
    )

    print(f"Обновлено строк: {updated}")

    print("Цена после нормального обновления:")
    show_products()

    banner("Шаг 15. Журнал безопасности")
    show_audit()



if __name__ == "__main__":
    main()