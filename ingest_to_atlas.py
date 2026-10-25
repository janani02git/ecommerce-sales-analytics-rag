import os
import json
from dotenv import load_dotenv
from pymongo import MongoClient
from langchain_huggingface import HuggingFaceEmbeddings

# Load environment variables from .env
load_dotenv()

MONGO_URI = os.getenv("MONGODB_ATLAS_URI")
DB_NAME = os.getenv("DB_NAME", "sales_analytics_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "sales_and_reviews")

def ingest_data():
    if not MONGO_URI:
        raise ValueError("MONGODB_ATLAS_URI is not set in the .env file!")

    # 1. Connect to MongoDB Atlas
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    # Clear existing collection to avoid duplicates on re-runs
    collection.delete_many({})
    print(f"Cleared existing documents in {DB_NAME}.{COLLECTION_NAME}.")

    # 2. Load mock sales data
    data_path = "data/mock_sales_data.json"
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Could not find {data_path}. Run generate_data.py first!")

    with open(data_path, "r", encoding="utf-8") as f:
        sales_records = json.load(f)

    # 3. Initialize Free Local Embedding Model (384 dimensions)
    print("Loading free local embedding model (all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    print(f"Generating vector embeddings and inserting {len(sales_records)} records into MongoDB Atlas...")

    # 4. Process records: Generate vector embedding for customer reviews
    for record in sales_records:
        review_text = record.get("customer_review", "")
        # Create vector embedding locally
        vector = embeddings.embed_query(review_text)
        
        # Attach the vector field to the document
        record["review_embedding"] = vector
        
    # Insert documents into MongoDB
    collection.insert_many(sales_records)
    print("Successfully ingested all records with local vector embeddings into MongoDB Atlas!")

    # Print vector index setup instructions (Note: numDimensions is 384 for this model)
    print("\n--- NEXT CONFIGURATION REQUIRED IN MONGODB ATLAS UI ---")
    print("Go to your Atlas Cluster -> Database -> Atlas Search -> Create Index (JSON Editor)")
    print(f"Target Database: {DB_NAME} | Target Collection: {COLLECTION_NAME}")
    print("Index Name: vector_index")
    print("Paste this JSON configuration:")
    print("""
{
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
}
    """)

if __name__ == "__main__":
    ingest_data()