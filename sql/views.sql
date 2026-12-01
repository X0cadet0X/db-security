DROP VIEW IF EXISTS v_products_public;

CREATE VIEW v_products_public AS
SELECT
    id,
    name,
    price
FROM products;


DROP VIEW IF EXISTS v_users_ml_safe;

CREATE VIEW v_users_ml_safe AS
SELECT
    id,
    substr(username, 1, 1) || '***' AS username_masked,
    role
FROM users;


DROP VIEW IF EXISTS v_ml_features_public;

CREATE VIEW v_ml_features_public AS
SELECT
    'user_' || f.user_id AS pseudo_user,
    f.feature_name,
    f.feature_value,
    f.updated_at
FROM ml_features AS f
JOIN users AS u ON u.id = f.user_id
WHERE u.role = 'customer';