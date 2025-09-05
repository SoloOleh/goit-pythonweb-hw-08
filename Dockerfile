# НЕ slim, як просили
FROM python:3.13

ENV PYTHONDONTWRITEBYTECODE=1             PYTHONUNBUFFERED=1             PIP_NO_CACHE_DIR=1

WORKDIR /app

# Копіюємо маніфести та код
COPY pyproject.toml README.md alembic.ini ./
COPY app ./app
COPY alembic ./alembic
COPY start.sh ./start.sh

# Встановлюємо залежності та сам пакет із pyproject.toml
RUN pip install --upgrade pip &&             pip install . &&             chmod +x /app/start.sh

EXPOSE 8000
CMD ["./start.sh"]
