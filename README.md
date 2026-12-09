# Python News App

API для постов новостей. Один и тот же HTTP-слой может работать с тремя хранилищами:

- **FakeDB** — фейковая база данных для быстрого запуска и проверки;
- **PostgreSQL**
- **MongoDB**

HTTP-слой не зависит от конкретной БД: он работает через общий интерфейс `Storage`, поэтому хранилище выбирается переменной окружения.

## Возможности API

| Метод    | Путь     | Действие            |
|----------|----------|---------------------|
| `GET`    | `/posts` | вернуть все посты   |
| `POST`   | `/posts` | создать пост        |
| `PUT`    | `/posts` | обновить пост        |
| `DELETE` | `/posts` | удалить пост         |

Данные принимаются в теле JSON. Ответ в следующем формате:

```json
{
  "ID": 1,
  "Title": "Hello",
  "Content": "World",
  "AuthorID": 10,
  "AuthorName": "Alice",
  "CreatedAt": 1700000000,
  "PublishedAt": 0
}
```

Статусы: `200` — успех, `404` — пост не найден или неизвестный путь, `500` — ошибка базы/ограничений, `501` — неподдерживаемый метод. Ошибки возвращаются обычным текстом.

## Структура

```
python_news_app/
├── api.py                  # HTTP/API-слой
├── server.py               # точка входа, выбор хранилища
├── schema.sql              # для PostgreSQL
└── storage/
    ├── base.py             # модель Post и интерфейс Storage
    ├── fake_db.py          # фейковая БД
    ├── postgres_db.py      # PostgreSQL через psycopg
    └── mongo_db.py         # MongoDB через pymongo
```

## Требования

- Python 3.10+;
- для FakeDB внешние зависимости не нужны;
- для PostgreSQL: сервер PostgreSQL и драйвер `psycopg` 3 (`pip install "psycopg"`);
- для MongoDB: установленный сервер MongoDB (локально — 8.0, уже запущен как сервис) и драйвер `pymongo` (`pip install pymongo`);
- `curl` — для проверки запросов.

## Запуск

Все команды выполняются из корня проекта. Хранилище выбирается переменной `NEWS_DB` (`fake` по умолчанию). Порт задаётся `PORT` (по умолчанию `8080`), адрес — `HOST` (по умолчанию `0.0.0.0`).

### Docker Compose: nginx + приложение + PostgreSQL

Поднимает весь стек одной командой: `nginx` принимает HTTPS и проксирует в приложение, приложение работает с PostgreSQL, наружу опубликован только nginx.

```bash
# один раз: сгенерировать пароль БД и TLS-сертификат (файлы не попадают в git)
./scripts/bootstrap.sh

# собрать образ и запустить стек
docker compose up -d --build

# проверить, что все контейнеры healthy
docker compose ps
```

Проверка:

```bash
# чтение
curl -k https://localhost/posts

# запись в БД через API
curl -k -X POST https://localhost/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":9001,"Title":"Compose Test","Content":"ok","AuthorID":9001,"AuthorName":"Tester"}'

# проверка записи напрямую в БД
docker compose exec db psql -U postgres -d posts \
  -c 'SELECT id, title FROM posts WHERE id = 9001;'
```

Как устроено:

- **nginx** — единственный сервис с `ports`: 80 (редирект на HTTPS) и 443.
- **app** и **db** не публикуют порты на хост, доступны только внутри сети `appnet`.
- пароль PostgreSQL и TLS-ключ передаются через `secrets:` (файлы `secrets/` и `certs/`), а не лежат в `compose.yaml`;
- `schema.sql` применяется автоматически при первом старте БД (на пустом томе `pgdata`);
- `depends_on` + `healthcheck` гарантируют, что приложение стартует после готовности БД.

Порты на хосте задаются в `.env` (см. `.env.example`): если 443 занят, например GitLab, поставьте `APP_HTTPS_PORT=8443` и обращайтесь на `https://localhost:8443`.

Остановка:

```bash
docker compose down       # остановить и удалить контейнеры, данные БД сохранятся
docker compose down -v    # вместе с томом БД (данные будут потеряны)
```

### HTTPS

Сервер умеет работать по HTTPS напрямую: если заданы `TLS_CERT` и `TLS_KEY`, он поднимает TLS и принимает только защищённые соединения.

```bash
# самоподписанный сертификат для localhost (только для разработки)
./scripts/gen_cert.sh

PORT=8443 \
TLS_CERT=certs/cert.pem \
TLS_KEY=certs/key.pem \
python3 server.py
```

Сервер: `https://localhost:8443`. Проверка с доверием к локальному сертификату:

```bash
curl --cacert certs/cert.pem https://localhost:8443/posts
# либо, если сертификат не проверяется:
curl -k https://localhost:8443/posts
```

Оба параметра обязательны и задаются вместе. `TLS_CERT` — путь к цепочке сертификатов (PEM), `TLS_KEY` — путь к приватному ключу (PEM). Минимальная версия TLS — 1.2.

В Docker сертификаты не нужно копировать в образ — смонтируйте их в контейнер:

```bash
docker run -d --name my_app -p 8443:8443 \
  -v "$PWD/certs:/certs:ro" \
  -e PORT=8443 \
  -e TLS_CERT=/certs/cert.pem \
  -e TLS_KEY=/certs/key.pem \
  my_app

curl -k https://localhost:8443/posts
```

> Самоподписанный сертификат подходит только для локальной разработки: браузеры и клиенты будут ругаться на неизвестный центр. Для реального домена используйте сертификат от доверенного CA (например, Let's Encrypt), либо терминируйте TLS на реверс-прокси (nginx/Caddy/Traefik) и оставьте приложение на HTTP внутри сети — так обычно и делают в продакшене, потому что прокси умеет сам обновлять сертификаты и перенаправлять HTTP на HTTPS.

---

### FakeDB (по умолчанию)

```bash
python3 server.py
# или
NEWS_DB=fake python3 server.py
```

Сервер: `http://localhost:8080`. При старте в памяти уже есть два тестовых поста; данные теряются при перезапуске.

### PostgreSQL

```bash
# установка (Debian/Ubuntu)
sudo apt install -y postgresql postgresql-client
pip install "psycopg"

# пользователь, база и схема
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'postgres';"
sudo -u postgres createdb posts
sudo -u postgres psql -d posts < schema.sql

# запуск
NEWS_DB=postgres \
POSTGRES_DSN='postgres://postgres:postgres@localhost:5432/posts' \
python3 server.py
```

Схема создаёт таблицы `authors` и `posts` с внешним ключом `posts.author_id → authors.id`. Данные сохраняются между перезапусками.

### MongoDB

```
# установка сервера, инструментов и shell
sudo apt update
sudo apt install -y mongodb-org mongodb-mongosh

# запуск и автозапуск
sudo systemctl enable --now mongod
```


#### Запуск

```bash
# проверка, что сервис работает (порт 127.0.0.1:27017)
sudo systemctl status mongod
mongosh --quiet --eval 'db.runCommand({ ping: 1 })'

# драйвер Python (в venv проекта)
pip install pymongo

# запуск приложения
NEWS_DB=mongo \
MONGO_URI='mongodb://localhost:27017/' \
MONGO_DB='go-news' \
python3 server.py
```


> `pymongo` должен быть доступен тому интерпретатору, которым запускается сервер. Если драйвер поставлен в venv проекта, сначала выполните `source venv/bin/activate`.


## Тесты

Во всех случаях сервер запускается одной из команд выше, а запросы отправляются на `http://localhost:8080`. Для наглядности используется `-w '\nHTTP %{http_code}\n'`, чтобы видеть статус. Если включён HTTPS (см. раздел HTTPS), замените адрес на `https://localhost:8443` и добавьте `-k` (или `--cacert certs/cert.pem`).

### 1. FakeDB

```bash
# исходное состояние: два поста
curl -s http://localhost:8080/posts

# создание
curl -s -w '\nHTTP %{http_code}\n' -X POST http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":9001,"Title":"Doc Test","Content":"created","AuthorID":9001,"AuthorName":"Test Author","CreatedAt":1700000000,"PublishedAt":0}'

# проверка, что пост появился
curl -s http://localhost:8080/posts

# обновление
curl -s -w '\nHTTP %{http_code}\n' -X PUT http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":9001,"Title":"Doc Test Updated","Content":"updated","AuthorID":9001,"AuthorName":"Test Author","CreatedAt":1700000000,"PublishedAt":1700000100}'

# удаление
curl -s -w '\nHTTP %{http_code}\n' -X DELETE http://localhost:8080/posts \
  -H 'Content-Type: application/json' -d '{"ID":9001}'

```


### 2. PostgreSQL

```bash
# запуск API
NEWS_DB=postgres python3 server.py

# те же запросы, что и для FakeDB
curl -s http://localhost:8080/posts

curl -s -w '\nHTTP %{http_code}\n' -X POST http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":9001,"Title":"Doc Test","Content":"created","AuthorID":9001,"AuthorName":"Test Author","CreatedAt":1700000000,"PublishedAt":0}'

curl -s http://localhost:8080/posts

curl -s -w '\nHTTP %{http_code}\n' -X PUT http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":9001,"Title":"Doc Test Updated","Content":"updated","AuthorID":9001,"AuthorName":"Test Author","CreatedAt":1700000000,"PublishedAt":1700000100}'

curl -s -w '\nHTTP %{http_code}\n' -X DELETE http://localhost:8080/posts \
  -H 'Content-Type: application/json' -d '{"ID":9001}'

# проверка напрямую в базе
PGPASSWORD=postgres psql "postgres://postgres:postgres@localhost:5432/posts" \
  -c "SELECT p.id, p.title, a.name AS author FROM posts p JOIN authors a ON a.id = p.author_id ORDER BY p.id;"
```


### 3. MongoDB

```bash
# запуск API
NEWS_DB=mongo MONGO_URI='mongodb://localhost:27017/' MONGO_DB='go-news' python3 server.py

# те же запросы, что и для FakeDB
curl -s http://localhost:8080/posts

curl -s -w '\nHTTP %{http_code}\n' -X POST http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":9001,"Title":"Doc Test","Content":"created","AuthorID":9001,"AuthorName":"Test Author","CreatedAt":1700000000,"PublishedAt":0}'

curl -s http://localhost:8080/posts

curl -s -w '\nHTTP %{http_code}\n' -X PUT http://localhost:8080/posts \
  -H 'Content-Type: application/json' \
  -d '{"ID":9001,"Title":"Doc Test Updated","Content":"updated","AuthorID":9001,"AuthorName":"Test Author","CreatedAt":1700000000,"PublishedAt":1700000100}'

curl -s -w '\nHTTP %{http_code}\n' -X DELETE http://localhost:8080/posts \
  -H 'Content-Type: application/json' -d '{"ID":9001}'

# проверка напрямую через mongosh
mongosh --quiet 'mongodb://localhost:27017/go-news' \
  --eval 'db.posts.find({}, {_id: 0}).toArray()'
```
