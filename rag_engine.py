import os
from dotenv import load_dotenv
from pymongo import MongoClient
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_mongodb import MongoDBAtlasVectorSearch
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# Load environment variables
load_dotenv()

MONGO_URI = os.getenv("MONGODB_ATLAS_URI")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DB_NAME = os.getenv("DB_NAME", "sales_analytics_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "sales_and_reviews")

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def get_rag_chain():
    if not MONGO_URI:
        raise ValueError("MONGODB_ATLAS_URI is not set in the .env file!")

    # 1. Connect to MongoDB Atlas
    client = MongoClient(MONGO_URI)
    collection = client[DB_NAME][COLLECTION_NAME]

    # 2. Initialize the Free Local Embedding Model
    print("Initializing embedding model...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # 3. Connect LangChain to MongoDB Atlas Vector Search
    vector_store = MongoDBAtlasVectorSearch(
        collection=collection,
        embedding=embeddings,
        index_name="vector_index",
        text_key="customer_review",
        embedding_key="review_embedding"
    )

    # 4. Initialize Official Groq LLM with active model ID
    llm = ChatGroq(
        model_name="openai/gpt-oss-20b",
        temperature=0.2,
        groq_api_key=GROQ_API_KEY
    )

    # 5. Create Retriever
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )

    # 6. Define Prompt Template
    template = (
        "You are an AI assistant for e-commerce sales analytics. "
        "Use the given context from customer reviews to answer the question. "
        "If you don't know the answer, say that you don't know.\n\n"
        "Context:\n{context}\n\n"
        "Question:\n{question}"
    )
    prompt = ChatPromptTemplate.from_template(template)

    # 7. Construct Pure LCEL Chain
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return rag_chain, retriever

if __name__ == "__main__":
    chain, retriever = get_rag_chain()
    query = "What are customers saying about the battery life or quality of electronics?"
    print(f"\nTest Query: '{query}'\n")
    
    # Invoke chain
    response = chain.invoke(query)
    print("--- RAG Response ---")
    print(response)
    
    # Retrieve source documents for inspection
    source_docs = retriever.invoke(query)
    print("\n--- Source Documents Retrieved ---")
    for doc in source_docs:
        print(f"- Category: {doc.metadata.get('category')} | Region: {doc.metadata.get('region')} | Review: {doc.page_content}")