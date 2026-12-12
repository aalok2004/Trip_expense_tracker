from fastapi import APIRouter, Depends, HTTPException
from database.connection import get_db

router = APIRouter(prefix="/test-db", tags=["Database Test"])


@router.get("/")
async def test_db_connection(db=Depends(get_db)):
  try:
    # Send a ping command to verify the database connection is alive
    await db.command("ping")
    collections = await db.list_collection_names()
    return {
        "status": "success",
        "message": "Connected to MongoDB successfully!",
        "database": db.name,
        "collections": collections,
    }
  except Exception as e:
    raise HTTPException(
        status_code=500, detail=f"Database connection failed: {str(e)}"
    )

@router.get("/users")
async def get_all_users(db=Depends(get_db)):

    users = []

    async for user in db["users"].find():
        user["_id"] = str(user["_id"])
        users.append(user)

    print("All users:", users)

    return users
