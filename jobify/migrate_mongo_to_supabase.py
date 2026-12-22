import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

import django

load_dotenv(Path(__file__).resolve().parent / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jobify.settings")
django.setup()

from portal.models import User, Job, Application

client = MongoClient(os.environ["MONGODB_URI"])
mongo_db = client[os.getenv("MONGODB_DB", "jobify")]


def convert_document(document):
    document = dict(document)
    document["id"] = str(document.pop("_id"))
    return document


def migrate_users():
    for document in mongo_db.users.find():
        data = convert_document(document)
        User.objects.update_or_create(
            id=data["id"],
            defaults={key: value for key, value in data.items() if key != "id"}
        )

    print("Users migrated:", User.objects.count())


def migrate_jobs():
    for document in mongo_db.jobs.find():
        data = convert_document(document)
        Job.objects.update_or_create(
            id=data["id"],
            defaults={key: value for key, value in data.items() if key != "id"}
        )

    print("Jobs migrated:", Job.objects.count())


def migrate_applications():
    for document in mongo_db.applications.find():
        data = convert_document(document)
        Application.objects.update_or_create(
            id=data["id"],
            defaults={key: value for key, value in data.items() if key != "id"}
        )

    print("Applications migrated:", Application.objects.count())


if __name__ == "__main__":
    migrate_users()
    migrate_jobs()
    migrate_applications()

    client.close()
    print("MongoDB to Supabase migration completed!")