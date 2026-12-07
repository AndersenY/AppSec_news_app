# Python News App (REST API, многослойно)

Простое REST API-приложение (аналог Go-проекта) с 4 методами:
- `GET /posts`
- `POST /posts`
- `PUT /posts`
- `DELETE /posts`

## Слои

- `storage/base.py` — модель `Post` и общий интерфейс `Storage`
- `storage/fake_db.py` — фейковая БД (in-memory), используется для проверки
- `storage/postgres_db.py` — реализация интерфейса для PostgreSQL
- `storage/mongo_db.py` — реализация интерфейса для MongoDB
- `api.py` — HTTP/REST слой (не зависит от конкретной БД)
- `server.py` — сборка приложения (по умолчанию с `FakeDB`)

## Запуск (проверка с фейковой БД)

```bash
python3 python_news_app/server.py
```

Сервер: `http://localhost:8080`

## Примеры

```bash
curl http://localhost:8080/posts
```

```bash
curl -X POST http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":3,"Title":"New","Content":"Hello","AuthorID":1,"AuthorName":"Alice","CreatedAt":0,"PublishedAt":0}'
```

```bash
curl -X PUT http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":3,"Title":"Updated","Content":"Hello 2","AuthorID":1,"AuthorName":"Alice","CreatedAt":0,"PublishedAt":0}'
```

```bash
curl -X DELETE http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":3}'
```

## Примечание

- Для PostgreSQL нужна зависимость `psycopg`.
- Для MongoDB нужна зависимость `pymongo`.
- В текущей конфигурации проверка и запуск выполняются с `FakeDB`.
