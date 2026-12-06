# Online Store API

## Установка

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

## Запуск

Из папки `project`:

```bash
uvicorn main:app --reload
```

Документация API: http://127.0.0.1:8000/docs
