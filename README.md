# Система агрегации новостей с кластеризацией

Гибридный курсовой проект:
- `backend-django`: админ-панель и модель данных
- `backend-fastapi`: парсинг, NLP, кластеризация и API поиска
- `frontend-react`: пользовательский интерфейс

## Структура проекта

```text
backend-django/
  manage.py
  news_project/
  news/
backend-fastapi/
  app/
    main.py
    parser.py
    nlp.py
    repository.py
  tests/
frontend-react/
  src/
docs/
```

## Требования
- Python 3.10+
- Node.js 20+
- Docker 24+ и Docker Compose v2 (опционально, для запуска в контейнерах)

## Запуск в Docker (один шаг)

В корне есть `docker-compose.yml`, поднимающий три сервиса: Django, FastAPI и nginx с собранным React-фронтом. БД SQLite шарится между Django и FastAPI через общий volume `db-data`.

```bash
docker compose up --build
```

Адреса:
- Django Admin: `http://localhost:8020/admin/`
- FastAPI Swagger: `http://localhost:8021/docs`
- Frontend: `http://localhost:5173/`

Остановить и удалить контейнеры:

```bash
docker compose down
```

Полная очистка (включая БД-volume):

```bash
docker compose down -v
```

Если фронт собирается под другой адрес API (например, на сервере), задайте `VITE_API_BASE` через build-args:

```bash
docker compose build --build-arg VITE_API_BASE=https://api.example.com frontend
docker compose up
```

## Быстрый запуск всего проекта одной командой

В корне репозитория есть универсальный лаунчер `run.py` (а также обёртки `start.sh` и `start.bat`). Он сам создаёт виртуальные окружения, ставит зависимости, делает миграции, ставит npm-пакеты и запускает все три сервиса параллельно.

macOS / Linux:

```bash
./start.sh
```

Windows:

```bat
start.bat
```

Альтернативно (любая ОС):

```bash
python run.py
```

После запуска будут доступны:
- Django Admin: `http://127.0.0.1:8020/admin/`
- FastAPI Swagger: `http://127.0.0.1:8021/docs`
- Frontend: `http://127.0.0.1:5173/`

Порты можно переопределить через переменные окружения:

```bash
DJANGO_PORT=8020 FASTAPI_PORT=8021 FRONTEND_PORT=5173 python run.py
```

Остановить все сервисы — `Ctrl+C` в том же терминале.

## Запуск backend Django

```bash
cd backend-django
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8020
```

Админ-панель: `http://127.0.0.1:8020/admin/`

Если порты `8000`/`8001` заняты (например, Docker), используйте `8020`/`8021` как выше. Адрес API для фронта задаётся в `frontend-react/.env.development` (`VITE_API_BASE`).

## Запуск backend FastAPI

```bash
cd backend-fastapi
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8021
```

API: `http://127.0.0.1:8021`

Основные endpoint'ы:
- `POST /parse`
- `POST /cluster`
- `POST /search`
- `GET /news`

## Запуск frontend React

```bash
cd frontend-react
npm install
npm run dev
```

Интерфейс: `http://127.0.0.1:5173`

## Smoke-тесты API

```bash
cd backend-fastapi
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Примечание по развертыванию
- Для production рекомендуется: строгий CORS, переменные окружения для секретов, reverse proxy (Nginx + systemd + uvicorn/gunicorn).
