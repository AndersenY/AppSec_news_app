try:
    from api import API
    from storage.fake_db import FakeDB
    # from storage.postgres_db import PostgresDB
    # from storage.mongo_db import MongoDB
except ModuleNotFoundError:
    from python_news_app.api import API
    from python_news_app.storage.fake_db import FakeDB
    # from python_news_app.storage.postgres_db import PostgresDB
    # from python_news_app.storage.mongo_db import MongoDB


def create_app(db=None):
    """Собирает приложение. Для проверки используется FakeDB."""
    return API(db or FakeDB())


def main():
    # Проверка/запуск по умолчанию идет в связке с фейковой БД.
    db = FakeDB()

    # Для реальных БД достаточно заменить реализацию:
    # db = PostgresDB("postgres://postgres:postgres@localhost:5432/posts")
    # db = MongoDB("mongodb://localhost:27017/")

    api = create_app(db)
    api.serve(host="0.0.0.0", port=8080)


if __name__ == "__main__":
    main()
