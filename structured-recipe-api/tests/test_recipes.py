"""Tests for the recipes endpoints.

Run from the project root:
    python -m pytest
"""

from itertools import count

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import recipes

client = TestClient(app)

CARBONARA = {
    "title": "Spaghetti Carbonara",
    "cuisine": "Italian",
    "servings": 4,
    "ingredients": ["spaghetti", "eggs", "pancetta", "pecorino"],
}
TACOS = {
    "title": "Fish Tacos",
    "cuisine": "Mexican",
    "servings": 2,
    "ingredients": ["tortillas", "cod", "cabbage", "lime"],
}


@pytest.fixture(autouse=True)
def fresh_storage(monkeypatch):
    """Give every test an empty list and IDs that start at 1."""
    monkeypatch.setattr(recipes, "recipes_db", [])
    monkeypatch.setattr(recipes, "recipe_ids", count(start=1))


def test_list_starts_empty():
    response = client.get("/recipes")
    assert response.status_code == 200
    assert response.json() == []


def test_create_returns_201_and_the_new_recipe():
    response = client.post("/recipes", json=CARBONARA)
    assert response.status_code == 201
    assert response.json() == {"id": 1, **CARBONARA}


def test_ids_auto_increment():
    ids = [client.post("/recipes", json=CARBONARA).json()["id"] for _ in range(3)]
    assert ids == [1, 2, 3]


def test_list_returns_every_recipe():
    client.post("/recipes", json=CARBONARA)
    client.post("/recipes", json=TACOS)
    response = client.get("/recipes")
    assert response.status_code == 200
    assert response.json() == [{"id": 1, **CARBONARA}, {"id": 2, **TACOS}]


def test_get_one_recipe():
    client.post("/recipes", json=CARBONARA)
    client.post("/recipes", json=TACOS)
    response = client.get("/recipes/2")
    assert response.status_code == 200
    assert response.json() == {"id": 2, **TACOS}


def test_unknown_id_returns_404():
    response = client.get("/recipes/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Recipe not found"}


@pytest.mark.parametrize("field", list(CARBONARA))
def test_missing_field_returns_422(field):
    body = {key: value for key, value in CARBONARA.items() if key != field}
    assert client.post("/recipes", json=body).status_code == 422
    assert client.get("/recipes").json() == []


@pytest.mark.parametrize(
    ("field", "bad_value"),
    [
        ("title", ""),
        ("cuisine", ""),
        ("servings", 0),
        ("servings", "many"),
        ("ingredients", []),
        ("ingredients", "eggs"),
    ],
)
def test_invalid_field_returns_422(field, bad_value):
    body = {**CARBONARA, field: bad_value}
    assert client.post("/recipes", json=body).status_code == 422
    assert client.get("/recipes").json() == []


def test_every_endpoint_has_the_recipes_tag():
    """Swagger UI shows one section per tag, so the tag creates the section."""
    paths = client.get("/openapi.json").json()["paths"]
    tags = {
        f"{method.upper()} {path}": operation["tags"]
        for path, operations in paths.items()
        for method, operation in operations.items()
    }
    assert tags == {
        "GET /recipes": ["recipes"],
        "POST /recipes": ["recipes"],
        "GET /recipes/{id}": ["recipes"],
    }
