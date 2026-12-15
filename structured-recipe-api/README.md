# Structured Recipe API

A small FastAPI project that keeps the recipes endpoints in their own router
module, separate from `main.py`.

| File | What it is |
|---|---|
| `app/main.py` | Creates the app and includes the recipes router |
| `app/routers/recipes.py` | The recipe models, the in-memory list and the three endpoints |
| `tests/test_recipes.py` | Automated tests for every endpoint |
| `requirements.txt` | Python dependencies |

## How to run

Python 3.9 or newer. Run these in the project root (the folder that contains `app/`):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

On Windows, activate with `.venv\Scripts\activate` instead.

Then open the Swagger UI at <http://127.0.0.1:8000/docs>. The endpoints are
grouped in their own **recipes** section.

## Endpoints

| Method and path | What it does | Status codes |
|---|---|---|
| `GET /recipes` | Lists all recipes | 200 |
| `GET /recipes/{id}` | Returns one recipe | 200, or 404 if the ID does not exist |
| `POST /recipes` | Creates a recipe and assigns the next ID | 201, or 422 if a field is missing or invalid |

Create a recipe from a second terminal:

```bash
curl -X POST http://127.0.0.1:8000/recipes \
  -H "Content-Type: application/json" \
  -d '{"title": "Spaghetti Carbonara", "cuisine": "Italian", "servings": 4, "ingredients": ["spaghetti", "eggs", "pancetta", "pecorino"]}'
```

The first recipe gets `"id": 1`, the second `"id": 2`, and so on. Recipes are
stored in a Python list, so they are gone when the server restarts.

## Run the tests

```bash
python -m pytest
```
