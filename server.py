import os

try:
    from api import API
    from storage.fake_db import FakeDB
except ModuleNotFoundError:
    from python_news_app.api import API
    from python_news_app.storage.fake_db import FakeDB


def create_app(db=None):
    """Собирает приложение. По умолчанию используется FakeDB."""
    return API(db or FakeDB())


def make_db():
    """Выбирает хранилище по переменной окружения NEWS_DB.

    NEWS_DB=fake      — in-memory (по умолчанию)
    NEWS_DB=postgres  — PostgreSQL, DSN берётся из POSTGRES_DSN или POSTGRES_DSN_FILE
                       либо собирается из POSTGRES_HOST/POSTGRES_PORT/POSTGRES_USER/
                       POSTGRES_DB и POSTGRES_PASSWORD/POSTGRES_PASSWORD_FILE
    NEWS_DB=mongo     — MongoDB, URI берётся из MONGO_URI или MONGO_URI_FILE
    """
    backend = os.getenv("NEWS_DB", "fake").strip().lower()

    if backend == "postgres":
        try:
            from storage.postgres_db import PostgresDB
        except ModuleNotFoundError:
            from python_news_app.storage.postgres_db import PostgresDB

        dsn = None
        dsn_file = os.getenv("POSTGRES_DSN_FILE")
        if dsn_file:
            with open(dsn_file, "r", encoding="utf-8") as f:
                dsn = f.read().strip()
        if not dsn:
            dsn = os.getenv("POSTGRES_DSN")

        # Сборка DSN из отдельных переменных, если DSN не задан.
        if not dsn:
            from urllib.parse import quote
            password = os.getenv("POSTGRES_PASSWORD")
            password_file = os.getenv("POSTGRES_PASSWORD_FILE")
            if password_file:
                with open(password_file, "r", encoding="utf-8") as f:
                    password = f.read().strip()
            host = os.getenv("POSTGRES_HOST", "localhost")
            port = os.getenv("POSTGRES_PORT", "5432")
            user = os.getenv("POSTGRES_USER", "postgres")
            db = os.getenv("POSTGRES_DB", "posts")
            if password:
                dsn = f"postgres://{quote(user, safe='')}:{quote(password, safe='')}@{host}:{port}/{db}"
            else:
                dsn = f"postgres://{quote(user, safe='')}@{host}:{port}/{db}"

        if not dsn:
            raise ValueError("for NEWS_DB=postgres set POSTGRES_DSN or POSTGRES_DSN_FILE")
        return PostgresDB(dsn)

    if backend == "mongo":
        try:
            from storage.mongo_db import MongoDB
        except ModuleNotFoundError:
            from python_news_app.storage.mongo_db import MongoDB
        uri = None
        uri_file = os.getenv("MONGO_URI_FILE")
        if uri_file:
            with open(uri_file, "r", encoding="utf-8") as f:
                uri = f.read().strip()
        if not uri:
            uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
        return MongoDB(uri, db_name=os.getenv("MONGO_DB", "go-news"))

    if backend != "fake":
        raise ValueError(f"unknown NEWS_DB={backend!r} (expected: fake, postgres, mongo)")

    return FakeDB()


def main():
    db = make_db()
    print(f"DB backend: {type(db).__name__}")

    certfile = os.getenv("TLS_CERT") or None
    keyfile = os.getenv("TLS_KEY") or None
    if bool(certfile) != bool(keyfile):
        raise ValueError("TLS_CERT and TLS_KEY must be set together")

    api = create_app(db)
    api.serve(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8080")),
        certfile=certfile,
        keyfile=keyfile,
    )


if __name__ == "__main__":
    main()
