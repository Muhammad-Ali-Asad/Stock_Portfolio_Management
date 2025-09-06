from pymongo import MongoClient
from ..config import settings

def get_database():
    client = MongoClient(settings.mongodb_url)
    db = client[settings.database_name]
    try:
        yield db
    finally:
        client.close()
