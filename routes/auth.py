from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from database.connection import get_db
from schemas.user_schema import UserCreate
from services import user
from services.user import create_user

router = APIRouter(
    prefix="/auth",      # Adds /auth before all routes in this file
    tags=["Auth"]        # Groups endpoints cleanly in /docs
)

# Setup password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Request Schemas
class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/login")
async def login(data: LoginRequest):
    db = get_db()
    user = await db["users"].find_one({"email": data.email})
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
        
    return {"message": "Login successful"}


# Helper functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# # Register Endpoint -> POST /auth/register
# @router.post("/register", status_code=status.HTTP_201_CREATED)
# async def register(data: RegisterRequest):
#     db = get_db()
    
#     # 1. Check if email is already registered
#     existing_user = await db["users"].find_one({"email": data.email})
#     if existing_user:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Email is already registered"
#         )
    
#     # 2. Hash the password and prepare user document
#     new_user = {
#         "name": data.name,
#         "email": data.email,
#         "password": hash_password(data.password)
#     }
    
#     # 3. Insert into MongoDB
#     result = await db["users"].insert_one(new_user)
    
#     return {
#         "message": "User registered successfully",
#         "user_id": str(result)
#     }

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate):

    db=get_db()

    # Check if user already exists
    existing_user = await db["users"].find_one({
        "email": data.email
    })

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email is already registered"
        )

    # Prepare user data
    new_user = {
        "name": data.name,
        "email": data.email,
        "password": hash_password(data.password)
    }

    # Insert into MongoDB
    result = await db["users"].insert_one(new_user)

    return {
        "message": "User registered successfully",
        "user_id": str(result.inserted_id)
    }
