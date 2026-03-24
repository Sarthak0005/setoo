from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv
import os
import uuid

# Load env variables
load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

# Initialize Pinecone client
pc = Pinecone(api_key=PINECONE_API_KEY)

# Check if index exists
existing_indexes = [index.name for index in pc.list_indexes()]

if PINECONE_INDEX_NAME not in existing_indexes:
    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=384,  # sentence-transformers embedding size
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",       # or "gcp"
            region="us-east-1" # choose your region
        )
    )

# Connect to index
index = pc.Index(PINECONE_INDEX_NAME)


# Store embeddings
def store_embeddings(chunks, embeddings):
    vectors = []

    for i, chunk in enumerate(chunks):
        vectors.append({
            "id": str(uuid.uuid4()),
            "values": embeddings[i],
            "metadata": {
                "text": chunk.page_content,
                "source": "file_name",
                "chunk_id": i
            }
        })

    index.upsert(vectors=vectors)