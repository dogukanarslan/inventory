# Django Inventory API

A Django REST Framework API for managing inventory items.

## Requirements

- Python 3.13+
- PostgreSQL

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

## Development

Format and lint with ruff (configured in `pyproject.toml`):

```bash
ruff format
ruff check
```
