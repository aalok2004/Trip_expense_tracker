import os # Python's build in Operating System module to access environment variables

from pymongo import AsyncMongoClient # importing PyMongo's built-in asynchronous MongoDB client
from pymongo.asynchronous.database import AsyncDatabase 
from dotenv import load_dotenv # Load .env file into memory to access environment variables


load_dotenv() # load environment variables from .env file into memory to access them using os.getenv()

# Load environment variables for MongoDB connection
MONGODB_URI = os.getenv("MONGODB_URI") # For Local MongoDB connection : "mongodb://localhost:27017" 
DATABASE_NAME = os.getenv("DATABASE_NAME") # Database name to connect 


# Database class to hold the MongoDB client and database
class Database:
    client: AsyncMongoClient | None = None
    db: AsyncDatabase | None = None

# creating a single instance of the Database class to be used throughout the application
db_instance = Database()


#
async def connect_to_mongo():
    try:
        db_instance.client = AsyncMongoClient(MONGODB_URI) # prepares the configuration and internal connection pool in memory lazily connected waiting for first request .
        db_instance.db = db_instance.client[DATABASE_NAME] #  creates a lightweight reference to that database name

        await db_instance.client.admin.command("ping") # Sends a health check command to MOngoDB server
                                                       # ping return {"ok": 1.0} if the server is reachable and responsive

        print("Connected to MongoDB")

    except Exception:  # create a Exception if any error while connecting 
        if db_instance.client: # check if client is not none like connection is established 
            await db_instance.client.close() # close the connection

        # reset the DB instance attributes
        db_instance.client = None
        db_instance.db = None

        raise
    



async def close_mongo_connection():
    if db_instance.client:
        await db_instance.client.close()

        db_instance.client = None
        db_instance.db = None

        print("Closed MongoDB connection")


def get_db() -> AsyncDatabase:
    if db_instance.db is None:
        raise RuntimeError("Database is not initialized.")

    return db_instance.db

def test_connection():
    try:
        db_instance.client.admin.command("ping")
        print("MongoDB connected successfully!")
    except Exception as e:
        print("Connection failed:", e)