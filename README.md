# stud-api (v1)

Смирнов Григорий Витальевич, группа М261МБРАПС.

Демонстрация asyncio в FastAPI: эндпоинт `POST /calculate/`.

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Документация: http://127.0.0.1:8000/docs