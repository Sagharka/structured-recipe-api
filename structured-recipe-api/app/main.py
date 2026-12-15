"""Recipe API: the application entry point.

Run from the project root (the folder that contains app/):
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI

from app.routers import recipes

app = FastAPI(title="Recipe API")

app.include_router(recipes.router, prefix="/recipes", tags=["recipes"])
