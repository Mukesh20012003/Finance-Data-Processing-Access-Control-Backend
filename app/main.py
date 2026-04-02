from fastapi import FastAPI
from sqlalchemy import text
from app.db.session import engine
from app.db.init_db import create_tables
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.financial_record import router as financial_records_router
from app.routers.dashboard import router as dashboard_router

app = FastAPI(title="Finance Dashboard Backend")


@app.on_event("startup")
def on_startup():
    create_tables()


@app.get("/")
def root():
    return {"message": "Finance Dashboard Backend is running"}


@app.get("/health/db")
def check_db():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        return {"database": "connected", "result": result.scalar()}


app.include_router(auth_router)
app.include_router(users_router)
app.include_router(financial_records_router)
app.include_router(dashboard_router)