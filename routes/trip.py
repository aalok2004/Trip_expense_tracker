import os
import shutil
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from database.connection import get_db 
from schemas.trip import TripCreate, TripUpdate

router = APIRouter()

UPLOAD_DIR = "uploads/covers"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/new_trip", status_code=status.HTTP_201_CREATED)
async def create_new_trip(
 request:Request,
):
    data = await request.json()
    final_cover_path = data.get("cover_url")
    start_date = data.get("start_date")
    user_id = data.get("user_id")
    user_email = data.get("user_email")
    friend_email = data.get("friend_email")
    cover = data.get("cover")

    print("Received form data:",data)


    # 1. Handle file upload if a File was sent instead of a URL
    if cover and cover.filename:
        print(f"Received cover file: {cover.filename}, content type: {cover.content_type}")
        # Optional: validate file type
        if not cover.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Cover must be an image file",success=False)

        timestamp = int(datetime.utcnow().timestamp())
        safe_filename = f"{user_id}_{timestamp}_{cover.filename}"
        file_location = os.path.join(UPLOAD_DIR, safe_filename)

        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(cover.file, buffer)

        final_cover_path = f"/{file_location}"

    # 2. Build the MongoDB document
    trip_document = {
        "start_date": start_date,
        "cover": final_cover_path,
        "created_by": {
            "user_id": user_id,
            "email": user_email,
        },
        "members": [user_email],
        "created_at": datetime.utcnow(),
    }

    if friend_email:
        trip_document["members"].append(friend_email)

    # 3. Insert into MongoDB
    db = get_db()
    result = await db["trips"].insert_one(trip_document)
    # Note: If using synchronous PyMongo instead of Motor, remove 'await' above

    return {
        "message": "Trip created successfully",
        "trip_id": str(result.inserted_id),
        "trip": {
            "id": str(result.inserted_id),
            "start_date": start_date,
            "cover": final_cover_path,
            "members": trip_document["members"],
        },
        "success":True
    }
