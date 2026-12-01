import db
import secure_app
import vulnerable_app


def reset_db():
    db.init_db(force=True)


def get_prices():
    conn = db.get_connection()

    try:
        rows = conn.execute(
            """
            SELECT price
            FROM products
            ORDER BY id
            """
        ).fetchall()

        return [row["price"] for row in rows]

    finally:
        conn.close()


def get_product_price(product_id: int):
    conn = db.get_connection()

    try:
        row = conn.execute(
            """
            SELECT price
            FROM products
            WHERE id = ?
            """,
            (product_id,),
        ).fetchone()

        return row["price"] if row else None

    finally:
        conn.close()


def test_vulnerable_login_bypass():
    reset_db()

    user = vulnerable_app.login(
        username="admin' --",
        password="wrong_password",
    )

    assert user is not None, "Уязвимый вход должен был пустить инъекцию"
    assert user["username"] == "admin", "Ожидался вход под админом"


def test_secure_login_blocks_injection():
    reset_db()

    user = secure_app.login(
        username="admin' --",
        password="wrong_password",
    )

    assert user is None, "Защищённый вход должен был заблокировать инъекцию"


def test_secure_login_normal():
    reset_db()

    user = secure_app.login(
        username="customer",
        password="customer123",
    )

    assert user is not None, "Нормальный пользователь должен войти"
    assert user["username"] == "customer"


def test_secure_search_blocks_union():
    reset_db()

    payload = (
        "xyz%' UNION SELECT id, username, password_hash "
        "FROM users --"
    )

    rows = secure_app.search_products(payload)

    assert len(rows) == 0, "UNION-инъекция не должна вернуть данные пользователей"


def test_secure_update_blocks_mass_update():
    reset_db()

    before = get_prices()

    updated = secure_app.update_product_price(
        product_id=1,
        price="0 WHERE 1 --",
    )

    after = get_prices()

    assert updated == 0, "Защищённое обновление не должно обновить строки"
    assert before == after, "Цены не должны измениться"


def test_secure_update_normal():
    reset_db()

    updated = secure_app.update_product_price(
        product_id=2,
        price=999,
    )

    price = get_product_price(2)

    assert updated == 1, "Должна обновиться ровно одна строка"
    assert price == 999.0, "Цена должна стать 999.0"


def main():
    tests = [
        test_vulnerable_login_bypass,
        test_secure_login_blocks_injection,
        test_secure_login_normal,
        test_secure_search_blocks_union,
        test_secure_update_blocks_mass_update,
        test_secure_update_normal,
    ]

    failed = 0

    for test in tests:
        try:
            test()
            print(f"[PASS] {test.__name__}")
        except AssertionError as error:
            failed += 1
            print(f"[FAIL] {test.__name__}: {error}")
        except Exception as error:
            failed += 1
            print(f"[ERROR] {test.__name__}: {type(error).__name__}: {error}")

    if failed:
        print(f"\nПровалено тестов: {failed}")
        raise SystemExit(1)

    print("\nВсе тесты прошли успешно.")


if __name__ == "__main__":
    main()