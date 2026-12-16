from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from database.connection import get_db
from schemas.user_schema import UserCreate
from services import user
from services.user import create_user
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from services.jwt_services import create_access_token, verify_access_token

router = APIRouter(
    prefix="/auth",      # Adds /auth before all routes in this file
    tags=["Auth"]        # Groups endpoints cleanly in /docs
)

security = HTTPBearer()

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

        # Verify password hash
    if not verify_password(data.password, user["password"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
        
        # Generate JWT
    access_token = create_access_token({
       "sub": str(user["_id"]),
       "email": user["email"],
       "name": user["name"]
    })

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"]
        },
        "message": "Login successful"
    }


# Helper functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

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

        # Generate JWT
    access_token = create_access_token({
       "sub": str(result.inserted_id),
       "email": new_user["email"],
       "name": new_user["name"]
    })

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(result.inserted_id),
            "name": new_user["name"],
            "email": new_user["email"]
        },
        "message": "User registered successfully"
    }


@router.get("/me")
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    return {
        "user_id": payload.get("sub"),
        "email": payload.get("email"),
        "name": payload.get("name")
    }   
