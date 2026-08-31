-- Read-only verification: plaintext passwords must never be stored.
SELECT id, email, name, created_at,
       password_hash LIKE '$argon2id$%' AS uses_argon2id
FROM users ORDER BY created_at DESC LIMIT 20;
SELECT version_num FROM alembic_version;
