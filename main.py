import uvicorn
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from pydantic import BaseModel
from pymongo.asynchronous.database import AsyncDatabase
from routes.auth import router as auth_router
from routes.testDB import router as test_db
from fastapi.middleware.cors import CORSMiddleware

from database.connection import (
    connect_to_mongo,
    close_mongo_connection,
    get_db,
    test_connection
    
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    yield
    await close_mongo_connection()


app = FastAPI(lifespan=lifespan)

# Register your routes
app.include_router(auth_router)
app.include_router(test_db)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    test_connection()

@app.get("/")
def home():
    return {"message": "Trip Expense Tracker API is running"}


# Health Check
@app.get("/")
async def health():
    return {"message": "Server is running fine"}



if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)