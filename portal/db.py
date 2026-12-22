import os
from pymongo import MongoClient
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
_client = MongoClient(os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017/"))
db = _client[os.getenv("MONGODB_DB", "jobify")]
users = db["users"]
jobs = db["jobs"]
applications = db["applications"]
users.create_index("email", unique=True)
jobs.create_index([("title", "text"), ("company", "text"), ("location", "text")])
applications.create_index([("job_id", 1), ("candidate_id", 1)], unique=True)
