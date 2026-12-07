-- Схема для PostgreSQL-реализации из storage/postgres_db.py
-- Применение: sudo -u postgres psql -d posts < schema.sql

CREATE TABLE IF NOT EXISTS authors (
    id   BIGINT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS posts (
    id           BIGINT PRIMARY KEY,
    author_id    BIGINT NOT NULL REFERENCES authors (id),
    title        TEXT NOT NULL,
    content      TEXT NOT NULL,
    created_at   BIGINT NOT NULL DEFAULT 0,
    published_at BIGINT NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS posts_author_id_idx ON posts (author_id);
