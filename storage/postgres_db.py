from .base import Post, Storage

try:
    import psycopg
    from psycopg.rows import dict_row
except Exception:  # optional dependency
    psycopg = None
    dict_row = None


class PostgresDB(Storage):
    def __init__(self, connection_string: str) -> None:
        if psycopg is None:
            raise RuntimeError("psycopg is not installed")
        self.connection_string = connection_string

    def _connect(self):
        return psycopg.connect(self.connection_string, row_factory=dict_row)

    def posts(self) -> list[Post]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT p.id, p.title, p.content, p.author_id, a.name AS author_name,
                       p.created_at, p.published_at
                FROM posts p, authors a
                WHERE p.author_id = a.id
                ORDER BY p.id;
                """
            ).fetchall()
        return [Post(**row) for row in rows]

    def add_post(self, post: Post) -> None:
        with self._connect() as conn:
            with conn.transaction():
                row = conn.execute("SELECT id FROM authors WHERE id = %s", (post.author_id,)).fetchone()
                if row is None:
                    conn.execute(
                        "INSERT INTO authors (id, name) VALUES (%s, %s);",
                        (post.author_id, post.author_name),
                    )
                conn.execute(
                    """
                    INSERT INTO posts (id, author_id, title, content, created_at, published_at)
                    VALUES (%s, %s, %s, %s, %s, %s);
                    """,
                    (post.id, post.author_id, post.title, post.content, post.created_at, post.published_at),
                )

    def update_post(self, post: Post) -> None:
        with self._connect() as conn:
            with conn.transaction():
                cur = conn.execute(
                    """
                    UPDATE posts SET author_id=%s, title=%s, content=%s, published_at=%s
                    WHERE id=%s;
                    """,
                    (post.author_id, post.title, post.content, post.published_at, post.id),
                )
                if cur.rowcount != 1:
                    raise ValueError("post not found")

    def delete_post(self, post: Post) -> None:
        with self._connect() as conn:
            with conn.transaction():
                cur = conn.execute("DELETE FROM posts WHERE id=%s;", (post.id,))
                if cur.rowcount != 1:
                    raise ValueError("post not found")
