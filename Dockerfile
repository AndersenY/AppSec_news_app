# базовый образ
FROM python:3.12-slim

# директория внутри контейнера
WORKDIR /app

# логи сразу попадают в docker logs без буферизации
ENV PYTHONUNBUFFERED=1

# копируем проект внутрь контейнера
COPY . .

# устанавливаем зависимости
RUN pip install -r requirements.txt

# устанавливаем порты (8080 — HTTP, 8443 — HTTPS)
EXPOSE 8080 8443

# запускаем сервер
CMD ["python3", "server.py"]
