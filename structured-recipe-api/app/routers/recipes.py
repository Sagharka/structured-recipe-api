"""Recipes router: list, read and create recipes.

main.py adds the "/recipes" prefix and the "recipes" tag when it includes this
router, so the paths below are relative to /recipes.
"""

from itertools import count

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter()


class RecipeCreate(BaseModel):
    """What the client sends. There is no id here because the server assigns it."""

    title: str = Field(min_length=1, examples=["Spaghetti Carbonara"])
    cuisine: str = Field(min_length=1, examples=["Italian"])
    servings: int = Field(gt=0, examples=[4])
    ingredients: list[str] = Field(
        min_length=1, examples=[["spaghetti", "eggs", "pancetta", "pecorino"]]
    )


class Recipe(RecipeCreate):
    """What the API stores and returns: the same fields plus the id."""

    id: int


# In-memory storage (no database yet): it is empty again after a restart.
recipes_db: list[Recipe] = []
recipe_ids = count(start=1)  # next(recipe_ids) gives 1, then 2, then 3, ...


# The path is "" and not "/", so the URL is exactly /recipes.
@router.get("")
def list_recipes() -> list[Recipe]:
    """List all recipes."""
    return recipes_db


@router.get("/{id}")
def get_recipe(id: int) -> Recipe:
    """Get one recipe by its ID, or a 404 if it does not exist."""
    for recipe in recipes_db:
        if recipe.id == id:
            return recipe
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_recipe(recipe: RecipeCreate) -> Recipe:
    """Create a recipe. The server assigns the next ID."""
    new_recipe = Recipe(id=next(recipe_ids), **recipe.model_dump())
    recipes_db.append(new_recipe)
    return new_recipe
