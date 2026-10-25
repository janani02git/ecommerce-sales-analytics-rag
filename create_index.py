import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.operations import SearchIndexModel

# Load environment variables from .env
load_dotenv()

MONGO_URI = os.getenv("MONGODB_ATLAS_URI")
DB_NAME = os.getenv("DB_NAME", "sales_analytics_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "sales_and_reviews")

def create_vector_index():
    if not MONGO_URI:
        raise ValueError("MONGODB_ATLAS_URI is not set in the .env file!")

    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    # Define the Vector Search Index model
    search_index_model = SearchIndexModel(
        definition={
            "fields": [
                {
                    "type": "vector",
                    "path": "review_embedding",
                    "numDimensions": 384,
                    "similarity": "cosine"
                },
                {
                    "type": "filter",
                    "path": "category"
                },
                {
                    "type": "filter",
                    "path": "region"
                }
            ]
        },
        name="vector_index",
        type="vectorSearch"
    )

    # Create the search index on the collection
    result = collection.create_search_index(model=search_index_model)
    print(f"New search index request sent successfully! Index name: {result}")
    print("Atlas is now building your vector index in the background.")

if __name__ == "__main__":
    create_vector_index()