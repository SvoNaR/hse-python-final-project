# Электронный дневник успеваемости (gradebook-api)

**Автор:** Смирнов Григорий Витальевич, группа М261МБРАПС  
**Дисциплина:** Язык Python для разработчиков (итоговый проект 2026)

Бэкенд на FastAPI: учёт успеваемости студентов, прогноз риска неуспеваемости, авторизация, кеш Redis, фоновые задачи.

## Стек

Python 3.12, FastAPI, Pydantic, SQLAlchemy (async), SQLite, Redis, Alembic, Pytest, Docker Compose.

## Быстрый старт (локально)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

При первом запуске создаётся `data/grades.db`, подтягивается `data/students.csv`.

Swagger: http://127.0.0.1:8000/docs

## Docker

```bash
docker compose up --build
```

## Тесты

```bash
pytest
```

E2E: `examples/e2e/test_full_flow.py`

## Основные маршруты

| Префикс | Назначение |
|---------|------------|
| `/auth/` | регистрация, вход, refresh, смена пароля |
| `/diary/` | факультеты, группы, студенты, успеваемость, аналитика |
| `/grades/` | CRUD по legacy-таблице из дз 6–7 |
| `/appeals/`, `/calculate/` | задания из ранних дз |

## История версий

Снимки развития проекта лежат в папках `v1` … `v7` в корне репозитория курса (вместо git-коммитов — файлы `COMMIT_MESSAGE.txt`).