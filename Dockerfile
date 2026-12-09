# базовый образ
FROM python:3.12-slim

# директория внутри контейнера
WORKDIR /app

# копируем проект внутрь контейнера
COPY . .

# устанавливаем зависимости
RUN pip install -r requirements.txt

# устанавливаем порты (8080 — HTTP, 8443 — HTTPS)
EXPOSE 8080 8443

# запускаем сервер
CMD ["python3", "server.py"]
