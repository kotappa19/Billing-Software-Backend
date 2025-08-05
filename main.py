from fastapi import FastAPI
from database import create_db_and_tables
from routers import shop

app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

app.include_router(shop.router)
