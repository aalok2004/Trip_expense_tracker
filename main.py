import uvicorn # importing uvicorn ASGI Server for HTTP requests and responses handling
from contextlib import asynccontextmanager

from fastapi import FastAPI # FastAPI as API FRamwork
from fastapi.middleware.cors import CORSMiddleware # importing CORS Middleware to handle cross-origin requests

from database.connection import (
    connect_to_mongo,
    close_mongo_connection,
) # importing functions to connect and close MongoDB connection from database/connection.py

# importing routers for different endpoints from routes folder
from routes.auth import router as auth_router
from routes.testDB import router as test_db
from routes.trip import router as trip


# connect to MongoDB and close using lifespan of the FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo() # create connection
    yield
    await close_mongo_connection() # close connection

# app instance of FastAPI 
app = FastAPI(lifespan=lifespan)

# Include routers for different endpoints
app.include_router(auth_router)
app.include_router(test_db)
app.include_router(trip)

# CORS Middleware configuration to allow cross-origin requests from specified origins using Middleware
app.add_middleware(
    CORSMiddleware, # middleware class, agruments
    allow_origins=[   # allow requests from these origins
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True, # allow cookies and headers
    allow_methods=["*"], # allow all HTTP methods 
    allow_headers=["*"], # allow custom headers like Authorization, Content-Type, etc.
)


# decorator 
@app.get("/")
def home():
    return {"message": "Trip Expense Tracker API is running"}


# Health Check route 
@app.get("/health")
async def health():
    return {"message": "Server is running fine"}


# Handle when i run Python main.py then it run server unless uvicorn -main:app --reload is used
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True) 