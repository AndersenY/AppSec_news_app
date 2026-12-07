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
- для MongoDB: сервер MongoDB и драйвер `pymongo` (`sudo apt install python3-pymongo` или `pip install pymongo`);
- `curl` — для проверки запросов.

## Запуск

Все команды выполняются из корня проекта. Хранилище выбирается переменной `NEWS_DB` (`fake` по умолчанию). Порт задаётся `PORT` (по умолчанию `8080`), адрес — `HOST` (по умолчанию `0.0.0.0`).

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

`mongod` не входит в стандартные репозитории Ubuntu 26.04, поэтому его нужно установить отдельно. Если MongoDB уже установлена как сервис — просто запустите её:

```bash
sudo systemctl start mongod
sudo apt install -y python3-pymongo   # или: pip install pymongo
```

Если `mongod: command not found`, можно поднять локальный portable-экземпляр без root (вариант, который использовался при проверке):

```bash
# 1. Скачать MongoDB 4.4 и библиотеку libssl1.1 (нужна на Ubuntu 24.04+)
mkdir -p .devdb
cd .devdb
curl -sSL -O https://fastdl.mongodb.org/linux/mongodb-linux-x86_64-ubuntu2004-4.4.29.tgz
tar xzf mongodb-linux-x86_64-ubuntu2004-4.4.29.tgz
curl -sSL -O http://security.ubuntu.com/ubuntu/pool/main/o/openssl/libssl1.1_1.1.1f-1ubuntu2.24_amd64.deb
mkdir -p libssl11
dpkg-deb -x libssl1.1_1.1.1f-1ubuntu2.24_amd64.deb libssl11
cd ..

# 2. Запустить mongod (каталог данных нужно создать заранее — mongod его не создаёт)
mkdir -p .devdb/mongo-data
LD_LIBRARY_PATH=$PWD/.devdb/libssl11/usr/lib/x86_64-linux-gnu \
  .devdb/mongodb-linux-x86_64-ubuntu2004-4.4.29/bin/mongod \
  --dbpath $PWD/.devdb/mongo-data --port 27017 --bind_ip 127.0.0.1 \
  --fork --logpath $PWD/.devdb/mongod.log

sudo apt install -y python3-pymongo   # или: pip install pymongo

# 3. Запуск приложения
NEWS_DB=mongo \
MONGO_URI='mongodb://localhost:27017/' \
MONGO_DB='go-news' \
python3 server.py
```

> Версии MongoDB 5.0+ требуют AVX/AVX2. Если в виртуальной машине их нет (проверка: `lscpu | grep -o avx`), используйте 4.4, как в примере выше.


## Тесты

Во всех случаях сервер запускается одной из команд выше, а запросы отправляются на `http://localhost:8080`. Для наглядности используется `-w '\nHTTP %{http_code}\n'`, чтобы видеть статус.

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
NEWS_DB=mongo MONGO_URI='mongodb://localhost:27017/' python3 server.py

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

# проверка напрямую через pymongo
python3 - <<'PY'
from pymongo import MongoClient
posts = list(MongoClient("mongodb://localhost:27017/")["go-news"]["posts"].find({}, {"_id": 0}))
print(posts)
PY
```
